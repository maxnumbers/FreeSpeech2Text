"""
Unit tests for GPU detector module.
"""

import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.transcription.gpu_detector import GPUDetector


class TestGPUDetector:
    """Test cases for GPUDetector class."""

    @patch('src.transcription.gpu_detector.torch')
    @patch('src.transcription.gpu_detector.GPUtil')
    @patch('src.transcription.gpu_detector.psutil')
    def test_detect_cuda_device(self, mock_psutil, mock_gputil, mock_torch):
        """Test CUDA GPU detection with sufficient memory."""
        # Setup mocks
        mock_torch.cuda.is_available.return_value = True

        mock_gpu = Mock()
        mock_gpu.name = "NVIDIA RTX 3060"
        mock_gpu.memoryTotal = 8192  # 8GB in MB
        mock_gputil.getGPUs.return_value = [mock_gpu]

        # Test
        device_type, device_name, memory_gb = GPUDetector.detect_device()

        # Assertions
        assert device_type == 'cuda'
        assert device_name == "NVIDIA RTX 3060"
        assert memory_gb == 8.0

    @patch('src.transcription.gpu_detector.torch')
    @patch('src.transcription.gpu_detector.GPUtil')
    @patch('src.transcription.gpu_detector.psutil')
    def test_detect_cuda_insufficient_memory(self, mock_psutil, mock_gputil, mock_torch):
        """Test CUDA GPU detection with insufficient memory (< 2GB)."""
        # Setup mocks
        mock_torch.cuda.is_available.return_value = True

        mock_gpu = Mock()
        mock_gpu.name = "NVIDIA Old GPU"
        mock_gpu.memoryTotal = 1024  # Only 1GB
        mock_gputil.getGPUs.return_value = [mock_gpu]

        mock_psutil.virtual_memory.return_value.total = 16 * 1024**3  # 16GB

        # Test - should fallback to CPU due to insufficient GPU memory
        device_type, device_name, memory_gb = GPUDetector.detect_device()

        # Assertions
        assert device_type == 'cpu'
        assert device_name == 'CPU'

    @patch('src.transcription.gpu_detector.torch')
    @patch('src.transcription.gpu_detector.psutil')
    def test_detect_cpu_fallback_no_cuda(self, mock_psutil, mock_torch):
        """Test CPU fallback when CUDA is not available."""
        # Setup mocks
        mock_torch.cuda.is_available.return_value = False
        mock_psutil.virtual_memory.return_value.total = 16 * 1024**3  # 16GB

        # Test
        device_type, device_name, memory_gb = GPUDetector.detect_device()

        # Assertions
        assert device_type == 'cpu'
        assert device_name == 'CPU'
        assert memory_gb == 16.0

    @patch('src.transcription.gpu_detector.torch')
    @patch('src.transcription.gpu_detector.psutil')
    def test_detect_cpu_fallback_no_gpu(self, mock_psutil, mock_torch):
        """Test CPU fallback when CUDA available but no GPU found."""
        # Setup mocks
        mock_torch.cuda.is_available.return_value = True

        # Import error for GPUtil
        with patch.dict('sys.modules', {'GPUtil': None}):
            mock_psutil.virtual_memory.return_value.total = 8 * 1024**3  # 8GB

            # Test
            device_type, device_name, memory_gb = GPUDetector.detect_device()

            # Assertions - should fall back to CPU
            assert device_type == 'cpu'
            assert device_name == 'CPU'

    @patch('src.transcription.gpu_detector.torch')
    @patch('src.transcription.gpu_detector.GPUtil')
    def test_get_device_info_cuda(self, mock_gputil, mock_torch):
        """Test formatted device info string for CUDA."""
        # Setup mocks
        mock_torch.cuda.is_available.return_value = True

        mock_gpu = Mock()
        mock_gpu.name = "NVIDIA RTX 4090"
        mock_gpu.memoryTotal = 24576  # 24GB
        mock_gputil.getGPUs.return_value = [mock_gpu]

        # Test
        info = GPUDetector.get_device_info()

        # Assertions
        assert "NVIDIA RTX 4090" in info
        assert "24.0 GB VRAM" in info

    @patch('src.transcription.gpu_detector.torch')
    @patch('src.transcription.gpu_detector.psutil')
    def test_get_device_info_cpu(self, mock_psutil, mock_torch):
        """Test formatted device info string for CPU."""
        # Setup mocks
        mock_torch.cuda.is_available.return_value = False
        mock_psutil.virtual_memory.return_value.total = 32 * 1024**3  # 32GB

        # Test
        info = GPUDetector.get_device_info()

        # Assertions
        assert "CPU" in info
        assert "32.0 GB RAM" in info


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
