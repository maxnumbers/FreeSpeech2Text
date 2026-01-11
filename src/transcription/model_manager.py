"""
Model manager for FreeSpeech2Text.
Handles NeMo model loading, caching, and device management.
"""

import os
from pathlib import Path
import shutil


class ModelManager:
    """Manages NeMo ASR model loading and caching."""

    def __init__(self, cache_dir=None):
        """
        Initialize model manager.

        Args:
            cache_dir (str, optional): Custom cache directory. If None, uses default.
        """
        if cache_dir is None:
            # Use user's home directory for cache
            cache_dir = Path.home() / '.freespeech2text' / 'models'

        self.cache_dir = Path(cache_dir)
        self.model = None
        self.device = None
        self.model_name = None

    def _ensure_cache_dir(self):
        """Create cache directory if it doesn't exist."""
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            return True
        except Exception as e:
            print(f"Error creating cache directory: {e}")
            return False

    def _check_disk_space(self, required_gb=2.0):
        """
        Check if sufficient disk space is available.

        Args:
            required_gb (float): Required space in GB (default: 2.0)

        Returns:
            bool: True if sufficient space, False otherwise
        """
        try:
            stat = shutil.disk_usage(self.cache_dir.parent)
            free_gb = stat.free / (1024**3)

            if free_gb < required_gb:
                print(f"Warning: Low disk space ({free_gb:.1f}GB free, {required_gb}GB required)")
                return False

            return True

        except Exception as e:
            print(f"Warning: Could not check disk space: {e}")
            return True  # Proceed anyway

    def load_model(self, model_name="nvidia/parakeet-tdt-0.6b-v2", device='cuda', progress_callback=None):
        """
        Load NeMo ASR model with caching.

        First run: Downloads model to cache (~800MB)
        Subsequent runs: Loads from cache

        Args:
            model_name (str): HuggingFace model name
            device (str): Device to load model on ('cuda' or 'cpu')
            progress_callback (callable, optional): Callback for progress updates

        Returns:
            ASRModel: Loaded NeMo model, or None on failure
        """
        try:
            # Ensure cache directory exists
            if not self._ensure_cache_dir():
                print("Error: Could not create cache directory!")
                return None

            # Check disk space
            if not self._check_disk_space():
                print("Warning: Proceeding with low disk space...")

            # Import NeMo (can be slow on first import)
            if progress_callback:
                progress_callback("Importing NeMo toolkit...")

            try:
                import nemo.collections.asr as nemo_asr
            except ImportError:
                print("Error: NeMo toolkit not installed!")
                print("Please run: pip install nemo_toolkit[asr]")
                return None

            # Set NeMo cache directory
            os.environ['NEMO_CACHE_DIR'] = str(self.cache_dir)

            # Check if model is already cached
            model_cached = self._is_model_cached(model_name)

            if progress_callback:
                if model_cached:
                    progress_callback(f"Loading model from cache...")
                else:
                    progress_callback(f"Downloading model (~800MB, one-time only)...")

            # Load model
            print(f"Loading model: {model_name}")
            print(f"Device: {device}")
            print(f"Cache: {self.cache_dir}")

            self.model = nemo_asr.models.ASRModel.from_pretrained(
                model_name,
                map_location=device
            )

            self.device = device
            self.model_name = model_name

            print(f"[OK] Model loaded successfully on {device}")

            if progress_callback:
                progress_callback("Model ready!")

            return self.model

        except Exception as e:
            print(f"Error loading model: {e}")
            if progress_callback:
                progress_callback(f"Error: {str(e)}")
            return None

    def _is_model_cached(self, model_name):
        """
        Check if model is already cached locally.

        Args:
            model_name (str): Model name to check

        Returns:
            bool: True if cached, False otherwise
        """
        # Simple heuristic: check if cache directory has any .nemo files
        try:
            nemo_files = list(self.cache_dir.rglob('*.nemo'))
            return len(nemo_files) > 0
        except Exception:
            return False

    def unload_model(self):
        """Unload model from memory."""
        if self.model is not None:
            del self.model
            self.model = None

            # Force garbage collection
            import gc
            gc.collect()

            # Clear CUDA cache if available
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass

            print("Model unloaded from memory")

    def is_loaded(self):
        """
        Check if model is currently loaded.

        Returns:
            bool: True if model loaded, False otherwise
        """
        return self.model is not None

    def get_cache_size(self):
        """
        Get total size of model cache in MB.

        Returns:
            float: Cache size in MB
        """
        try:
            total_size = 0
            for path in self.cache_dir.rglob('*'):
                if path.is_file():
                    total_size += path.stat().st_size

            return total_size / (1024**2)  # Convert to MB

        except Exception as e:
            print(f"Error calculating cache size: {e}")
            return 0.0


# CLI test functionality
if __name__ == '__main__':
    import sys

    print("FreeSpeech2Text - Model Manager Test")
    print("=" * 60)

    # Import GPU detector
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
    from src.transcription.gpu_detector import GPUDetector

    # Detect device
    device_type, device_name, memory_gb = GPUDetector.detect_device()
    print(f"\nDetected Device: {device_type.upper()} - {device_name} ({memory_gb:.1f}GB)")

    # Create model manager
    manager = ModelManager()
    print(f"\nCache Directory: {manager.cache_dir}")

    # Check if model is cached
    model_name = "nvidia/parakeet-tdt-0.6b-v2"
    is_cached = manager._is_model_cached(model_name)
    print(f"Model Cached: {'Yes' if is_cached else 'No (will download on first load)'}")

    if is_cached:
        cache_size = manager.get_cache_size()
        print(f"Cache Size: {cache_size:.1f} MB")

    # Ask user if they want to load the model
    print("\n" + "=" * 60)
    response = input("Load model now? This will download ~800MB on first run (y/n): ").lower()

    if response == 'y':
        def progress_cb(message):
            print(f"  {message}")

        print("\nLoading model...")
        model = manager.load_model(model_name=model_name, device=device_type, progress_callback=progress_cb)

        if model:
            print("\n[OK] Model loaded successfully!")
            print(f"  Model Name: {manager.model_name}")
            print(f"  Device: {manager.device}")
            print(f"  Cache Size: {manager.get_cache_size():.1f} MB")

            # Unload model
            print("\nUnloading model...")
            manager.unload_model()
            print("[OK] Model unloaded")
        else:
            print("\n[X] Model loading failed!")
    else:
        print("\nSkipping model load. Run again with 'y' to test model loading.")
