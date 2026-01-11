"""
Transcriber for FreeSpeech2Text.
Handles async audio transcription using NeMo models.
"""

import tempfile
import os
from threading import Thread
import numpy as np


class Transcriber:
    """Asynchronous audio transcriber using NeMo models."""

    def __init__(self, model_manager, callback=None):
        """
        Initialize transcriber.

        Args:
            model_manager (ModelManager): Model manager instance
            callback (callable, optional): Callback function for results
                Signature: callback(text: str, success: bool, error: str = None)
        """
        self.model_manager = model_manager
        self.callback = callback
        self.transcribing = False

    def transcribe_async(self, audio_data, sample_rate=16000):
        """
        Transcribe audio in background thread.

        Args:
            audio_data (numpy.ndarray): Audio data to transcribe
            sample_rate (int): Audio sample rate (default: 16000)

        Returns:
            bool: True if transcription started, False otherwise
        """
        if self.transcribing:
            print("Warning: Already transcribing!")
            return False

        if not self.model_manager.is_loaded():
            print("Error: Model not loaded!")
            if self.callback:
                self.callback("", success=False, error="Model not loaded. Please load model first.")
            return False

        try:
            self.transcribing = True
            thread = Thread(
                target=self._transcribe_worker,
                args=(audio_data, sample_rate),
                daemon=True
            )
            thread.start()
            return True

        except Exception as e:
            print(f"Error starting transcription: {e}")
            self.transcribing = False
            if self.callback:
                self.callback("", success=False, error=str(e))
            return False

    def transcribe_sync(self, audio_data, sample_rate=16000):
        """
        Transcribe audio synchronously (blocking).

        Args:
            audio_data (numpy.ndarray): Audio data to transcribe
            sample_rate (int): Audio sample rate (default: 16000)

        Returns:
            tuple: (text: str, success: bool, error: str or None)
        """
        if not self.model_manager.is_loaded():
            return ("", False, "Model not loaded")

        try:
            # Save to temp file
            tmp_path = self._save_temp_audio(audio_data, sample_rate)

            if not tmp_path:
                return ("", False, "Failed to save audio to temp file")

            try:
                # Transcribe
                text = self._transcribe_file(tmp_path)
                return (text, True, None)

            finally:
                # Cleanup temp file
                self._cleanup_temp_file(tmp_path)

        except Exception as e:
            error_msg = f"Transcription error: {str(e)}"
            print(error_msg)
            return ("", False, error_msg)

    def _transcribe_worker(self, audio_data, sample_rate):
        """
        Worker thread for async transcription.

        Args:
            audio_data (numpy.ndarray): Audio data
            sample_rate (int): Sample rate
        """
        tmp_path = None

        try:
            # Save to temp file
            tmp_path = self._save_temp_audio(audio_data, sample_rate)

            if not tmp_path:
                if self.callback:
                    self.callback("", success=False, error="Failed to save audio")
                return

            # Transcribe
            text = self._transcribe_file(tmp_path)

            # Success callback
            if self.callback:
                self.callback(text, success=True, error=None)

        except Exception as e:
            error_msg = f"Transcription error: {str(e)}"
            print(error_msg)

            if self.callback:
                self.callback("", success=False, error=error_msg)

        finally:
            # Cleanup
            if tmp_path:
                self._cleanup_temp_file(tmp_path)

            self.transcribing = False

    def _save_temp_audio(self, audio_data, sample_rate):
        """
        Save audio data to temporary WAV file.

        Args:
            audio_data (numpy.ndarray): Audio data
            sample_rate (int): Sample rate

        Returns:
            str: Path to temp file, or None on error
        """
        try:
            import soundfile as sf

            # Create temp file
            fd, tmp_path = tempfile.mkstemp(suffix='.wav', prefix='freespeech2text_')
            os.close(fd)  # Close file descriptor

            # Write audio
            sf.write(tmp_path, audio_data, sample_rate)

            return tmp_path

        except Exception as e:
            print(f"Error saving temp audio: {e}")
            return None

    def _transcribe_file(self, audio_path):
        """
        Transcribe audio file using loaded model.

        Args:
            audio_path (str): Path to audio file

        Returns:
            str: Transcribed text
        """
        try:
            model = self.model_manager.model

            if model is None:
                raise Exception("Model not loaded")

            # Transcribe using NeMo model
            print(f"Transcribing: {audio_path}")
            output = model.transcribe([audio_path])

            # Extract text from output
            if isinstance(output, list) and len(output) > 0:
                # NeMo returns list of transcriptions
                result = output[0]

                # Handle different output formats
                if hasattr(result, 'text'):
                    text = result.text
                elif isinstance(result, str):
                    text = result
                else:
                    text = str(result)

                print(f"Transcription: {text}")
                return text

            else:
                print("Warning: Empty transcription result")
                return ""

        except Exception as e:
            print(f"Error in transcription: {e}")
            raise

    def _cleanup_temp_file(self, filepath):
        """
        Delete temporary file.

        Args:
            filepath (str): Path to file to delete
        """
        try:
            if filepath and os.path.exists(filepath):
                os.unlink(filepath)
        except Exception as e:
            print(f"Warning: Could not delete temp file {filepath}: {e}")

    def is_transcribing(self):
        """
        Check if currently transcribing.

        Returns:
            bool: True if transcribing, False otherwise
        """
        return self.transcribing


# CLI test functionality
if __name__ == '__main__':
    import sys
    import argparse

    print("FreeSpeech2Text - Transcriber Test")
    print("=" * 60)

    # Parse arguments
    parser = argparse.ArgumentParser(description="Test transcriber with audio file")
    parser.add_argument('audio_file', nargs='?', help='Path to WAV audio file to transcribe')
    args = parser.parse_args()

    if not args.audio_file:
        print("\nUsage: python transcriber.py <audio_file.wav>")
        print("\nNo audio file provided. You can:")
        print("  1. Record audio using: python src/audio/recorder.py")
        print("  2. Then test transcription: python src/transcription/transcriber.py test_recording.wav")
        sys.exit(0)

    if not os.path.exists(args.audio_file):
        print(f"\nError: Audio file not found: {args.audio_file}")
        sys.exit(1)

    # Import dependencies
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
    from src.transcription.gpu_detector import GPUDetector
    from src.transcription.model_manager import ModelManager

    # Detect device
    device_type, device_name, memory_gb = GPUDetector.detect_device()
    print(f"\nDevice: {device_type.upper()} - {device_name}")

    # Load model
    print("\nLoading model...")
    manager = ModelManager()

    def progress_cb(message):
        print(f"  {message}")

    model = manager.load_model(device=device_type, progress_callback=progress_cb)

    if not model:
        print("\n[X] Model loading failed!")
        sys.exit(1)

    # Create transcriber
    transcriber = Transcriber(manager)

    # Read audio file
    print(f"\nReading audio file: {args.audio_file}")
    try:
        import soundfile as sf
        audio_data, sample_rate = sf.read(args.audio_file)

        duration = len(audio_data) / sample_rate
        print(f"  Duration: {duration:.2f} seconds")
        print(f"  Sample Rate: {sample_rate} Hz")
        print(f"  Samples: {len(audio_data)}")

    except Exception as e:
        print(f"Error reading audio file: {e}")
        sys.exit(1)

    # Transcribe
    print("\nTranscribing (this may take a moment)...")
    text, success, error = transcriber.transcribe_sync(audio_data, sample_rate)

    print("\n" + "=" * 60)

    if success:
        print("[OK] Transcription successful!\n")
        print("Transcribed Text:")
        print("-" * 60)
        print(text)
        print("-" * 60)
    else:
        print(f"[X] Transcription failed!")
        print(f"Error: {error}")

    # Cleanup
    manager.unload_model()
