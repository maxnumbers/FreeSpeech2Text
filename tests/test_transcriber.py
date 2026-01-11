"""
Unit tests for transcriber and model manager modules.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock, mock_open
import numpy as np
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.transcription.model_manager import ModelManager
from src.transcription.transcriber import Transcriber


class TestModelManager:
    """Test cases for ModelManager class."""

    def test_model_manager_initialization_default(self):
        """Test model manager initializes with default cache directory."""
        manager = ModelManager()

        expected_cache = Path.home() / '.freespeech2text' / 'models'
        assert manager.cache_dir == expected_cache
        assert manager.model is None
        assert manager.device is None

    def test_model_manager_initialization_custom(self):
        """Test model manager with custom cache directory."""
        custom_cache = "/tmp/test_cache"
        manager = ModelManager(cache_dir=custom_cache)

        assert manager.cache_dir == Path(custom_cache)

    @patch('src.transcription.model_manager.Path.mkdir')
    def test_ensure_cache_dir(self, mock_mkdir):
        """Test cache directory creation."""
        manager = ModelManager()

        result = manager._ensure_cache_dir()

        assert result is True
        mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)

    @patch('src.transcription.model_manager.shutil.disk_usage')
    def test_check_disk_space_sufficient(self, mock_disk_usage):
        """Test disk space check with sufficient space."""
        manager = ModelManager()

        # Mock 10GB free
        mock_stat = Mock()
        mock_stat.free = 10 * 1024**3
        mock_disk_usage.return_value = mock_stat

        result = manager._check_disk_space(required_gb=2.0)

        assert result is True

    @patch('src.transcription.model_manager.shutil.disk_usage')
    def test_check_disk_space_insufficient(self, mock_disk_usage):
        """Test disk space check with insufficient space."""
        manager = ModelManager()

        # Mock 1GB free
        mock_stat = Mock()
        mock_stat.free = 1 * 1024**3
        mock_disk_usage.return_value = mock_stat

        result = manager._check_disk_space(required_gb=2.0)

        assert result is False

    def test_is_model_cached(self):
        """Test model cache detection."""
        manager = ModelManager()

        # Should return False for non-existent cache
        result = manager._is_model_cached("test_model")

        # Result depends on actual cache, but should not crash
        assert isinstance(result, bool)

    def test_is_loaded(self):
        """Test model loaded status."""
        manager = ModelManager()

        assert manager.is_loaded() is False

        manager.model = Mock()
        assert manager.is_loaded() is True

    def test_unload_model(self):
        """Test model unloading."""
        manager = ModelManager()
        manager.model = Mock()

        manager.unload_model()

        assert manager.model is None

    @patch('src.transcription.model_manager.Path.rglob')
    def test_get_cache_size(self, mock_rglob):
        """Test cache size calculation."""
        manager = ModelManager()

        # Mock files with sizes
        mock_file1 = Mock()
        mock_file1.is_file.return_value = True
        mock_file1.stat.return_value.st_size = 1024 * 1024  # 1 MB

        mock_file2 = Mock()
        mock_file2.is_file.return_value = True
        mock_file2.stat.return_value.st_size = 2 * 1024 * 1024  # 2 MB

        mock_rglob.return_value = [mock_file1, mock_file2]

        size = manager.get_cache_size()

        assert size == 3.0  # 3 MB total


class TestTranscriber:
    """Test cases for Transcriber class."""

    def test_transcriber_initialization(self):
        """Test transcriber initializes correctly."""
        mock_manager = Mock()
        mock_callback = Mock()

        transcriber = Transcriber(mock_manager, callback=mock_callback)

        assert transcriber.model_manager == mock_manager
        assert transcriber.callback == mock_callback
        assert transcriber.transcribing is False

    def test_is_transcribing(self):
        """Test transcribing status."""
        mock_manager = Mock()
        transcriber = Transcriber(mock_manager)

        assert transcriber.is_transcribing() is False

        transcriber.transcribing = True
        assert transcriber.is_transcribing() is True

    def test_transcribe_async_model_not_loaded(self):
        """Test async transcription fails when model not loaded."""
        mock_manager = Mock()
        mock_manager.is_loaded.return_value = False
        mock_callback = Mock()

        transcriber = Transcriber(mock_manager, callback=mock_callback)
        test_audio = np.random.randn(16000).astype(np.float32)

        result = transcriber.transcribe_async(test_audio)

        assert result is False
        mock_callback.assert_called_once()
        call_args = mock_callback.call_args[1]
        assert call_args['success'] is False
        assert 'not loaded' in call_args['error'].lower()

    def test_transcribe_async_already_transcribing(self):
        """Test async transcription fails when already transcribing."""
        mock_manager = Mock()
        transcriber = Transcriber(mock_manager)
        transcriber.transcribing = True

        test_audio = np.random.randn(16000).astype(np.float32)
        result = transcriber.transcribe_async(test_audio)

        assert result is False

    @patch('src.transcription.transcriber.Thread')
    def test_transcribe_async_starts_thread(self, mock_thread):
        """Test async transcription starts worker thread."""
        mock_manager = Mock()
        mock_manager.is_loaded.return_value = True

        transcriber = Transcriber(mock_manager)
        test_audio = np.random.randn(16000).astype(np.float32)

        mock_thread_instance = Mock()
        mock_thread.return_value = mock_thread_instance

        result = transcriber.transcribe_async(test_audio)

        assert result is True
        mock_thread_instance.start.assert_called_once()

    def test_transcribe_sync_model_not_loaded(self):
        """Test sync transcription fails when model not loaded."""
        mock_manager = Mock()
        mock_manager.is_loaded.return_value = False

        transcriber = Transcriber(mock_manager)
        test_audio = np.random.randn(16000).astype(np.float32)

        text, success, error = transcriber.transcribe_sync(test_audio)

        assert success is False
        assert text == ""
        assert "not loaded" in error.lower()

    @patch('src.transcription.transcriber.tempfile.mkstemp')
    @patch('src.transcription.transcriber.os.close')
    @patch('src.transcription.transcriber.sf.write')
    def test_save_temp_audio(self, mock_sf_write, mock_os_close, mock_mkstemp):
        """Test temporary audio file creation."""
        mock_manager = Mock()
        transcriber = Transcriber(mock_manager)

        mock_mkstemp.return_value = (123, '/tmp/test.wav')
        test_audio = np.random.randn(16000).astype(np.float32)

        result = transcriber._save_temp_audio(test_audio, 16000)

        assert result == '/tmp/test.wav'
        mock_os_close.assert_called_once_with(123)
        mock_sf_write.assert_called_once_with('/tmp/test.wav', test_audio, 16000)

    @patch('src.transcription.transcriber.os.path.exists')
    @patch('src.transcription.transcriber.os.unlink')
    def test_cleanup_temp_file(self, mock_unlink, mock_exists):
        """Test temporary file cleanup."""
        mock_manager = Mock()
        transcriber = Transcriber(mock_manager)

        mock_exists.return_value = True

        transcriber._cleanup_temp_file('/tmp/test.wav')

        mock_unlink.assert_called_once_with('/tmp/test.wav')

    def test_transcribe_file_success(self):
        """Test file transcription with mocked model."""
        mock_manager = Mock()
        mock_model = Mock()

        # Mock transcription output
        mock_output = Mock()
        mock_output.text = "Hello world"
        mock_model.transcribe.return_value = [mock_output]

        mock_manager.model = mock_model

        transcriber = Transcriber(mock_manager)

        result = transcriber._transcribe_file('/tmp/test.wav')

        assert result == "Hello world"
        mock_model.transcribe.assert_called_once_with(['/tmp/test.wav'])

    def test_transcribe_file_string_output(self):
        """Test file transcription with string output."""
        mock_manager = Mock()
        mock_model = Mock()

        # Mock string output (some models return strings directly)
        mock_model.transcribe.return_value = ["Hello world"]

        mock_manager.model = mock_model

        transcriber = Transcriber(mock_manager)

        result = transcriber._transcribe_file('/tmp/test.wav')

        assert result == "Hello world"

    def test_transcribe_file_no_model(self):
        """Test file transcription fails without model."""
        mock_manager = Mock()
        mock_manager.model = None

        transcriber = Transcriber(mock_manager)

        with pytest.raises(Exception):
            transcriber._transcribe_file('/tmp/test.wav')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
