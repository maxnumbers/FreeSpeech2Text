"""
Configuration manager for FreeSpeech2Text.
Handles loading and saving YAML configuration files.
"""

import yaml
from pathlib import Path
import os


class Config:
    """Manages application configuration."""

    DEFAULT_CONFIG = {
        'audio': {
            'sample_rate': 16000,
            'channels': 1,
            'default_device': None
        },
        'model': {
            'name': 'nvidia/parakeet-tdt-0.6b-v2',
            'cache_dir': '~/.freespeech2text/models'
        },
        'ui': {
            'theme': 'dark',
            'window_size': [800, 600]
        },
        'clipboard': {
            'auto_copy': True
        },
        'hotkeys': {
            'transcribe': '<ctrl>+<shift>+r',
            'record_toggle': '<ctrl>+<shift>+t'
        }
    }

    def __init__(self, config_path=None):
        """
        Initialize configuration manager.

        Args:
            config_path (str, optional): Path to config file. If None, uses default.
        """
        if config_path is None:
            # Look for config in current directory
            config_path = 'config.yaml'

        self.config_path = Path(config_path)
        self.config = self.DEFAULT_CONFIG.copy()

    def load(self):
        """
        Load configuration from file.

        Returns:
            bool: True if loaded successfully, False otherwise
        """
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    loaded_config = yaml.safe_load(f)

                # Merge with defaults (to handle missing keys)
                self.config = self._merge_configs(self.DEFAULT_CONFIG, loaded_config)

                print(f"Configuration loaded from: {self.config_path}")
                return True
            else:
                print(f"Config file not found: {self.config_path}")
                print("Using default configuration")
                return False

        except Exception as e:
            print(f"Error loading config: {e}")
            print("Using default configuration")
            return False

    def save(self):
        """
        Save configuration to file.

        Returns:
            bool: True if saved successfully, False otherwise
        """
        try:
            with open(self.config_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)

            print(f"Configuration saved to: {self.config_path}")
            return True

        except Exception as e:
            print(f"Error saving config: {e}")
            return False

    def get(self, *keys, default=None):
        """
        Get configuration value by key path.

        Args:
            *keys: Key path (e.g., 'audio', 'sample_rate')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        try:
            value = self.config
            for key in keys:
                value = value[key]
            return value

        except (KeyError, TypeError):
            return default

    def set(self, *keys, value):
        """
        Set configuration value by key path.

        Args:
            *keys: Key path (e.g., 'audio', 'sample_rate')
            value: Value to set

        Returns:
            bool: True if set successfully, False otherwise
        """
        try:
            # Navigate to parent dict
            target = self.config
            for key in keys[:-1]:
                if key not in target:
                    target[key] = {}
                target = target[key]

            # Set value
            target[keys[-1]] = value
            return True

        except Exception as e:
            print(f"Error setting config value: {e}")
            return False

    def _merge_configs(self, default, loaded):
        """
        Merge loaded config with defaults (deep merge).

        Args:
            default (dict): Default configuration
            loaded (dict): Loaded configuration

        Returns:
            dict: Merged configuration
        """
        if not loaded:
            return default.copy()

        merged = default.copy()

        for key, value in loaded.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configs(merged[key], value)
            else:
                merged[key] = value

        return merged


# CLI test functionality
if __name__ == '__main__':
    print("FreeSpeech2Text - Configuration Manager Test")
    print("=" * 60)

    # Create config manager
    config = Config()

    # Try to load config
    print("\nLoading configuration...")
    if config.load():
        print("[OK] Config loaded")
    else:
        print("⚠ Using default config")

    # Display current config
    print("\nCurrent Configuration:")
    print("-" * 60)
    print(yaml.dump(config.config, default_flow_style=False, sort_keys=False))

    # Test getting values
    print("\nTest: Getting values")
    sample_rate = config.get('audio', 'sample_rate')
    print(f"  audio.sample_rate = {sample_rate}")

    model_name = config.get('model', 'name')
    print(f"  model.name = {model_name}")

    auto_copy = config.get('clipboard', 'auto_copy')
    print(f"  clipboard.auto_copy = {auto_copy}")

    # Test setting values
    print("\nTest: Setting value")
    config.set('audio', 'sample_rate', value=44100)
    new_sample_rate = config.get('audio', 'sample_rate')
    print(f"  audio.sample_rate changed to: {new_sample_rate}")

    # Test saving
    print("\nTest: Saving configuration")
    response = input("Save test config to config.yaml? (y/n): ").lower()

    if response == 'y':
        # Reset to default first
        config.config = config.DEFAULT_CONFIG.copy()

        if config.save():
            print("[OK] Config saved successfully")
        else:
            print("[X] Config save failed")
    else:
        print("Skipped saving")

    print("\n[OK] Test complete")
