"""
GPU/CPU detection module for FreeSpeech2Text.
Detects available NVIDIA GPU or falls back to CPU.
"""

import sys


class GPUDetector:
    """Detects and validates GPU/CPU for model inference."""

    @staticmethod
    def detect_device():
        """
        Detect the best available device for model inference.

        Returns:
            tuple: (device_type: str, device_name: str, available_memory_gb: float)
                - device_type: 'cuda' or 'cpu'
                - device_name: Name of the device (e.g., 'NVIDIA RTX 3060' or 'CPU')
                - available_memory_gb: Available memory in GB
        """
        # Try to detect CUDA GPU
        try:
            import torch

            if torch.cuda.is_available():
                # CUDA is available, get GPU info
                try:
                    import GPUtil
                    gpus = GPUtil.getGPUs()

                    if gpus:
                        gpu = gpus[0]  # Use first GPU
                        memory_gb = gpu.memoryTotal / 1024  # Convert MB to GB

                        # Validate minimum 2GB requirement
                        if memory_gb >= 2.0:
                            return ('cuda', gpu.name, memory_gb)
                        else:
                            print(f"Warning: GPU has only {memory_gb:.1f}GB memory (minimum 2GB required). Falling back to CPU.")

                except ImportError:
                    # GPUtil not available, use basic torch info
                    gpu_name = torch.cuda.get_device_name(0)
                    # Estimate memory (PyTorch doesn't provide easy access without GPUtil)
                    memory_bytes = torch.cuda.get_device_properties(0).total_memory
                    memory_gb = memory_bytes / (1024**3)

                    if memory_gb >= 2.0:
                        return ('cuda', gpu_name, memory_gb)
                    else:
                        print(f"Warning: GPU has only {memory_gb:.1f}GB memory (minimum 2GB required). Falling back to CPU.")

                except Exception as e:
                    print(f"Warning: Error accessing GPU details: {e}. Falling back to CPU.")

        except ImportError:
            print("Warning: PyTorch not installed. Using CPU mode.")
        except Exception as e:
            print(f"Warning: Error detecting CUDA: {e}. Using CPU mode.")

        # Fallback to CPU
        try:
            import psutil
            memory_gb = psutil.virtual_memory().total / (1024**3)
            return ('cpu', 'CPU', memory_gb)
        except ImportError:
            # If psutil not available, return unknown memory
            return ('cpu', 'CPU', 0.0)

    @staticmethod
    def get_device_info():
        """
        Get formatted device information string.

        Returns:
            str: Human-readable device info (e.g., "NVIDIA RTX 3060 (8.0 GB)")
        """
        device_type, device_name, memory_gb = GPUDetector.detect_device()

        if device_type == 'cuda':
            return f"{device_name} ({memory_gb:.1f} GB VRAM)"
        else:
            return f"{device_name} ({memory_gb:.1f} GB RAM)"


# CLI test functionality
if __name__ == '__main__':
    print("FreeSpeech2Text - GPU Detection Test")
    print("=" * 50)

    device_type, device_name, memory_gb = GPUDetector.detect_device()

    print(f"\nDetected Device:")
    print(f"  Type: {device_type.upper()}")
    print(f"  Name: {device_name}")
    print(f"  Memory: {memory_gb:.2f} GB")
    print(f"\nFormatted Info: {GPUDetector.get_device_info()}")

    # Additional validation
    if device_type == 'cuda':
        print("\n[OK] GPU acceleration available!")
        print("  Transcription will run on NVIDIA GPU for faster performance.")
    else:
        print("\n[OK] CPU mode enabled")
        print("  Transcription will run on CPU (slower but functional).")

    # Check if minimum requirements are met
    MIN_MEMORY_GB = 2.0
    if memory_gb >= MIN_MEMORY_GB:
        print(f"\n[OK] Memory check passed ({memory_gb:.1f}GB >= {MIN_MEMORY_GB}GB required)")
    else:
        print(f"\n[X] Warning: Low memory ({memory_gb:.1f}GB < {MIN_MEMORY_GB}GB recommended)")
        print("  Application may run slowly or fail with large audio files.")
