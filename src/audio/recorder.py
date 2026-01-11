"""
Audio recorder for FreeSpeech2Text.
Handles threaded audio recording from microphone.
"""

import sounddevice as sd
import soundfile as sf
import numpy as np
from threading import Thread, Event
import queue
import time


class AudioRecorder:
    """Threaded audio recorder for microphone input."""

    def __init__(self, sample_rate=16000, channels=1):
        """
        Initialize audio recorder.

        Args:
            sample_rate (int): Recording sample rate in Hz (default: 16000 for NeMo)
            channels (int): Number of audio channels (default: 1 for mono)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.recording = False
        self.audio_queue = queue.Queue()
        self.audio_data = []
        self.record_thread = None
        self.stop_event = Event()
        self.device_id = None
        self.start_time = None

    def start_recording(self, device_id=None):
        """
        Start recording audio in a separate thread.

        Args:
            device_id (int, optional): Specific device ID to use. None for default.

        Returns:
            bool: True if recording started successfully, False otherwise
        """
        if self.recording:
            print("Warning: Already recording!")
            return False

        try:
            self.device_id = device_id
            self.recording = True
            self.audio_data = []
            self.stop_event.clear()
            self.start_time = time.time()

            # Start recording thread
            self.record_thread = Thread(target=self._record_worker, daemon=True)
            self.record_thread.start()

            return True

        except Exception as e:
            print(f"Error starting recording: {e}")
            self.recording = False
            return False

    def _record_worker(self):
        """Worker thread for audio recording."""
        try:
            def callback(indata, frames, time_info, status):
                """Callback for audio stream."""
                if status:
                    print(f"Recording status: {status}")

                # Add audio data to queue
                self.audio_queue.put(indata.copy())

            # Open audio stream
            with sd.InputStream(
                device=self.device_id,
                channels=self.channels,
                samplerate=self.sample_rate,
                callback=callback,
                blocksize=1024
            ):
                # Record until stop event is set
                while not self.stop_event.is_set():
                    time.sleep(0.1)

        except Exception as e:
            print(f"Error in recording worker: {e}")
        finally:
            self.recording = False

    def stop_recording(self):
        """
        Stop recording and return the audio data.

        Returns:
            numpy.ndarray: Recorded audio data, or None if no recording
        """
        if not self.recording:
            print("Warning: Not currently recording!")
            return None

        try:
            # Signal stop
            self.stop_event.set()

            # Wait for thread to finish (with timeout)
            if self.record_thread:
                self.record_thread.join(timeout=2.0)

            # Collect all audio data from queue
            while not self.audio_queue.empty():
                try:
                    chunk = self.audio_queue.get_nowait()
                    self.audio_data.append(chunk)
                except queue.Empty:
                    break

            # Concatenate all chunks
            if self.audio_data:
                audio_array = np.concatenate(self.audio_data, axis=0)
                duration = len(audio_array) / self.sample_rate
                print(f"Recording complete: {duration:.2f} seconds, {len(audio_array)} samples")
                return audio_array
            else:
                print("Warning: No audio data recorded!")
                return None

        except Exception as e:
            print(f"Error stopping recording: {e}")
            return None
        finally:
            self.recording = False

    def get_duration(self):
        """
        Get current recording duration in seconds.

        Returns:
            float: Recording duration, or 0 if not recording
        """
        if self.recording and self.start_time:
            return time.time() - self.start_time
        return 0.0

    def is_recording(self):
        """
        Check if currently recording.

        Returns:
            bool: True if recording, False otherwise
        """
        return self.recording

    def get_current_level(self):
        """
        Get current audio level (for visual feedback).

        Returns:
            float: Audio level 0.0-1.0, or 0.0 if not recording
        """
        if not self.recording or self.audio_queue.empty():
            return 0.0

        try:
            # Peek at latest chunk without removing it
            latest_chunk = list(self.audio_queue.queue)[-1]

            # Calculate RMS (root mean square) level
            rms = np.sqrt(np.mean(latest_chunk**2))

            # Normalize to 0-1 range (typical speech is ~0.1-0.3 RMS)
            # Amplify by 5x for better visual feedback
            level = min(1.0, float(rms) * 5.0)

            return level

        except Exception as e:
            return 0.0

    def save_to_file(self, audio_data, filepath):
        """
        Save audio data to WAV file.

        Args:
            audio_data (numpy.ndarray): Audio data to save
            filepath (str): Path to save WAV file

        Returns:
            bool: True if saved successfully, False otherwise
        """
        try:
            sf.write(filepath, audio_data, self.sample_rate)
            print(f"Audio saved to: {filepath}")
            return True
        except Exception as e:
            print(f"Error saving audio file: {e}")
            return False


# CLI test functionality
if __name__ == '__main__':
    import sys
    import os

    # Add src to path for device manager import
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
    from src.audio.device_manager import DeviceManager

    print("FreeSpeech2Text - Audio Recorder Test")
    print("=" * 60)

    # Show available devices
    devices = DeviceManager.get_input_devices()
    print(f"\nAvailable input devices:")
    for dev in devices:
        print(f"  [{dev['id']}] {dev['name']}")

    # Get default device
    default = DeviceManager.get_default_device()
    if default:
        print(f"\nUsing default device: [{default['id']}] {default['name']}")
        device_id = default['id']
    else:
        print("\nError: No input device found!")
        sys.exit(1)

    # Create recorder
    recorder = AudioRecorder(sample_rate=16000, channels=1)

    # Record for 5 seconds
    print("\nStarting 5-second recording...")
    print("Speak now!")

    if recorder.start_recording(device_id=device_id):
        # Record for 5 seconds
        for i in range(5, 0, -1):
            print(f"  Recording... {i} seconds remaining (duration: {recorder.get_duration():.1f}s)")
            time.sleep(1)

        # Stop and get audio
        audio_data = recorder.stop_recording()

        if audio_data is not None:
            # Save to file
            output_file = "test_recording.wav"
            if recorder.save_to_file(audio_data, output_file):
                print(f"\n[OK] Test recording saved to: {output_file}")
                print(f"  Duration: {len(audio_data) / recorder.sample_rate:.2f} seconds")
                print(f"  Samples: {len(audio_data)}")
                print(f"  Sample Rate: {recorder.sample_rate} Hz")
                print(f"  Channels: {recorder.channels}")
        else:
            print("\n[X] Recording failed - no audio data captured!")
    else:
        print("\n[X] Failed to start recording!")
