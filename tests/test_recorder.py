"""
Unit tests for audio recorder module.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import numpy as np
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.audio.recorder import AudioRecorder


class TestAudioRecorder:
    """Test cases for AudioRecorder class."""

    def test_recorder_initialization(self):
        """Test recorder initializes with correct parameters."""
        recorder = AudioRecorder(sample_rate=16000, channels=1)

        assert recorder.sample_rate == 16000
        assert recorder.channels == 1
        assert recorder.recording is False
        assert recorder.audio_data == []

    def test_recorder_custom_parameters(self):
        """Test recorder with custom sample rate and channels."""
        recorder = AudioRecorder(sample_rate=44100, channels=2)

        assert recorder.sample_rate == 44100
        assert recorder.channels == 2

    @patch('src.audio.recorder.sd.InputStream')
    @patch('src.audio.recorder.Thread')
    def test_start_recording(self, mock_thread, mock_stream):
        """Test starting recording creates thread."""
        recorder = AudioRecorder()

        # Mock thread
        mock_thread_instance = Mock()
        mock_thread.return_value = mock_thread_instance

        # Start recording
        result = recorder.start_recording(device_id=0)

        assert result is True
        assert recorder.recording is True
        assert recorder.device_id == 0
        mock_thread_instance.start.assert_called_once()

    def test_start_recording_while_already_recording(self):
        """Test that starting recording twice returns False."""
        recorder = AudioRecorder()
        recorder.recording = True

        result = recorder.start_recording()

        assert result is False

    def test_stop_recording_not_recording(self):
        """Test stopping when not recording returns None."""
        recorder = AudioRecorder()

        result = recorder.stop_recording()

        assert result is None

    @patch('src.audio.recorder.Thread')
    def test_stop_recording_with_data(self, mock_thread):
        """Test stopping recording returns audio data."""
        recorder = AudioRecorder(sample_rate=16000)
        recorder.recording = True
        recorder.start_time = 0

        # Mock thread
        mock_thread_instance = Mock()
        recorder.record_thread = mock_thread_instance

        # Add mock audio data
        test_audio_1 = np.random.randn(1024, 1).astype(np.float32)
        test_audio_2 = np.random.randn(1024, 1).astype(np.float32)
        recorder.audio_queue.put(test_audio_1)
        recorder.audio_queue.put(test_audio_2)

        # Stop recording
        result = recorder.stop_recording()

        assert result is not None
        assert len(result) == 2048  # 1024 + 1024
        assert recorder.recording is False
        mock_thread_instance.join.assert_called_once()

    def test_get_duration_not_recording(self):
        """Test duration is 0 when not recording."""
        recorder = AudioRecorder()

        duration = recorder.get_duration()

        assert duration == 0.0

    @patch('src.audio.recorder.time.time')
    def test_get_duration_while_recording(self, mock_time):
        """Test duration calculation while recording."""
        recorder = AudioRecorder()
        recorder.recording = True
        recorder.start_time = 100.0
        mock_time.return_value = 105.0

        duration = recorder.get_duration()

        assert duration == 5.0

    def test_is_recording(self):
        """Test is_recording status."""
        recorder = AudioRecorder()

        assert recorder.is_recording() is False

        recorder.recording = True
        assert recorder.is_recording() is True

    @patch('src.audio.recorder.sf.write')
    def test_save_to_file_success(self, mock_write):
        """Test saving audio to file."""
        recorder = AudioRecorder(sample_rate=16000)
        test_audio = np.random.randn(8000, 1).astype(np.float32)

        result = recorder.save_to_file(test_audio, "test.wav")

        assert result is True
        mock_write.assert_called_once_with("test.wav", test_audio, 16000)

    @patch('src.audio.recorder.sf.write')
    def test_save_to_file_failure(self, mock_write):
        """Test save file handles errors."""
        recorder = AudioRecorder()
        test_audio = np.random.randn(8000, 1).astype(np.float32)
        mock_write.side_effect = Exception("Write error")

        result = recorder.save_to_file(test_audio, "test.wav")

        assert result is False


class TestDeviceManager:
    """Test cases for DeviceManager class (imported in recorder)."""

    @patch('src.audio.device_manager.sd.query_devices')
    def test_get_input_devices(self, mock_query):
        """Test getting input devices."""
        from src.audio.device_manager import DeviceManager

        # Mock devices
        mock_query.return_value = [
            {'name': 'Mic 1', 'max_input_channels': 2, 'default_samplerate': 44100},
            {'name': 'Mic 2', 'max_input_channels': 1, 'default_samplerate': 16000},
            {'name': 'Speaker', 'max_input_channels': 0, 'default_samplerate': 48000},  # Output only
        ]

        devices = DeviceManager.get_input_devices()

        assert len(devices) == 2  # Only input devices
        assert devices[0]['name'] == 'Mic 1'
        assert devices[0]['channels'] == 2
        assert devices[1]['name'] == 'Mic 2'

    @patch('src.audio.device_manager.sd.query_devices')
    @patch('src.audio.device_manager.sd.default')
    def test_get_default_device(self, mock_default, mock_query):
        """Test getting default device."""
        from src.audio.device_manager import DeviceManager

        mock_default.device = [0, None]  # Input device ID 0
        mock_query.return_value = {
            'name': 'Default Mic',
            'max_input_channels': 1,
            'default_samplerate': 44100
        }

        device = DeviceManager.get_default_device()

        assert device is not None
        assert device['name'] == 'Default Mic'
        assert device['channels'] == 1

    @patch('src.audio.device_manager.sd.query_devices')
    def test_validate_device_valid(self, mock_query):
        """Test device validation with valid device."""
        from src.audio.device_manager import DeviceManager

        mock_query.return_value = {'max_input_channels': 1}

        is_valid = DeviceManager.validate_device(0)

        assert is_valid is True

    @patch('src.audio.device_manager.sd.query_devices')
    def test_validate_device_invalid(self, mock_query):
        """Test device validation with invalid device."""
        from src.audio.device_manager import DeviceManager

        mock_query.side_effect = Exception("Device not found")

        is_valid = DeviceManager.validate_device(999)

        assert is_valid is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
