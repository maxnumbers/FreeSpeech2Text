"""
Audio device manager for FreeSpeech2Text.
Handles microphone enumeration and selection.
"""

import sounddevice as sd


class DeviceManager:
    """Manages audio input devices (microphones)."""

    @staticmethod
    def get_input_devices():
        """
        Get list of available audio input devices (microphones).

        Returns:
            list: List of dictionaries containing device info:
                [
                    {
                        'id': int,
                        'name': str,
                        'channels': int,
                        'sample_rate': float
                    },
                    ...
                ]
        """
        devices = sd.query_devices()
        input_devices = []

        for i, dev in enumerate(devices):
            # Filter for input devices (max_input_channels > 0)
            if dev['max_input_channels'] > 0:
                input_devices.append({
                    'id': i,
                    'name': dev['name'],
                    'channels': dev['max_input_channels'],
                    'sample_rate': dev['default_samplerate']
                })

        return input_devices

    @staticmethod
    def get_default_device():
        """
        Get the system's default input device.

        Returns:
            dict: Default device info, or None if no input device found
        """
        try:
            default_id = sd.default.device[0]  # Input device
            device = sd.query_devices(default_id)

            if device['max_input_channels'] > 0:
                return {
                    'id': default_id,
                    'name': device['name'],
                    'channels': device['max_input_channels'],
                    'sample_rate': device['default_samplerate']
                }
        except Exception as e:
            print(f"Warning: Could not get default device: {e}")

        # Fallback: return first available input device
        devices = DeviceManager.get_input_devices()
        return devices[0] if devices else None

    @staticmethod
    def validate_device(device_id):
        """
        Validate that a device ID exists and supports input.

        Args:
            device_id (int): Device ID to validate

        Returns:
            bool: True if device is valid, False otherwise
        """
        try:
            device = sd.query_devices(device_id)
            return device['max_input_channels'] > 0
        except Exception:
            return False

    @staticmethod
    def get_device_info(device_id):
        """
        Get detailed information about a specific device.

        Args:
            device_id (int): Device ID

        Returns:
            dict: Device information, or None if device not found
        """
        try:
            device = sd.query_devices(device_id)
            if device['max_input_channels'] > 0:
                return {
                    'id': device_id,
                    'name': device['name'],
                    'channels': device['max_input_channels'],
                    'sample_rate': device['default_samplerate'],
                    'hostapi': device['hostapi']
                }
        except Exception as e:
            print(f"Error getting device info: {e}")

        return None


# CLI test functionality
if __name__ == '__main__':
    print("FreeSpeech2Text - Audio Device Manager Test")
    print("=" * 60)

    # Get all input devices
    devices = DeviceManager.get_input_devices()

    print(f"\nFound {len(devices)} input device(s):\n")

    for dev in devices:
        print(f"  [{dev['id']}] {dev['name']}")
        print(f"      Channels: {dev['channels']}")
        print(f"      Sample Rate: {dev['sample_rate']} Hz")
        print()

    # Get default device
    default = DeviceManager.get_default_device()
    if default:
        print(f"Default Input Device: [{default['id']}] {default['name']}")
    else:
        print("Warning: No default input device found!")

    # Validation test
    if devices:
        test_id = devices[0]['id']
        is_valid = DeviceManager.validate_device(test_id)
        print(f"\nValidation test for device {test_id}: {'[OK] Passed' if is_valid else '[X] Failed'}")
