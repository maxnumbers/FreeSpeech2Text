"""
Hotkey manager for FreeSpeech2Text.
Handles global hotkey registration and callbacks.
"""

from pynput import keyboard


class HotkeyManager:
    """Manages global hotkey listeners."""

    def __init__(self):
        """Initialize hotkey manager."""
        self.listener = None
        self.hotkeys = {}
        self.running = False

    def register_hotkey(self, hotkey_string, callback):
        """
        Register a global hotkey.

        Args:
            hotkey_string (str): Hotkey string (e.g., '<ctrl>+<shift>+r')
            callback (callable): Function to call when hotkey is pressed

        Returns:
            bool: True if registered successfully, False otherwise
        """
        try:
            self.hotkeys[hotkey_string] = callback
            return True

        except Exception as e:
            print(f"Error registering hotkey {hotkey_string}: {e}")
            return False

    def start(self):
        """
        Start listening for hotkeys.

        Returns:
            bool: True if started successfully, False otherwise
        """
        if self.running:
            print("Warning: Hotkey listener already running!")
            return False

        if not self.hotkeys:
            print("Warning: No hotkeys registered!")
            return False

        try:
            # Create global hotkey listener
            self.listener = keyboard.GlobalHotKeys(self.hotkeys)
            self.listener.start()
            self.running = True

            print(f"Hotkey listener started with {len(self.hotkeys)} hotkey(s)")
            for hotkey in self.hotkeys.keys():
                print(f"  - {hotkey}")

            return True

        except Exception as e:
            print(f"Error starting hotkey listener: {e}")
            self.running = False
            return False

    def stop(self):
        """
        Stop listening for hotkeys.

        Returns:
            bool: True if stopped successfully, False otherwise
        """
        if not self.running:
            return True

        try:
            if self.listener:
                self.listener.stop()
                self.listener = None

            self.running = False
            print("Hotkey listener stopped")
            return True

        except Exception as e:
            print(f"Error stopping hotkey listener: {e}")
            return False

    def is_running(self):
        """
        Check if hotkey listener is running.

        Returns:
            bool: True if running, False otherwise
        """
        return self.running

    def clear_hotkeys(self):
        """Clear all registered hotkeys."""
        was_running = self.running

        # Stop listener if running
        if was_running:
            self.stop()

        # Clear hotkeys
        self.hotkeys.clear()

        # Restart if was running
        if was_running:
            print("Warning: Cleared hotkeys while listener was running. Restart listener to apply changes.")


# CLI test functionality
if __name__ == '__main__':
    import time

    print("FreeSpeech2Text - Hotkey Manager Test")
    print("=" * 60)

    # Create manager
    manager = HotkeyManager()

    # Define test callbacks
    def on_test_hotkey():
        print("\n>>> Test hotkey pressed! (Ctrl+Shift+T)")

    def on_quit_hotkey():
        print("\n>>> Quit hotkey pressed! (Ctrl+Shift+Q)")
        print("Stopping listener...")
        manager.stop()

    # Register hotkeys
    print("\nRegistering hotkeys...")
    manager.register_hotkey('<ctrl>+<shift>+t', on_test_hotkey)
    manager.register_hotkey('<ctrl>+<shift>+q', on_quit_hotkey)

    # Start listener
    print("\nStarting hotkey listener...")
    if manager.start():
        print("\n" + "=" * 60)
        print("Hotkey listener active!")
        print("  Press Ctrl+Shift+T to test")
        print("  Press Ctrl+Shift+Q to quit")
        print("=" * 60)

        # Keep running until stopped
        try:
            while manager.is_running():
                time.sleep(0.1)

        except KeyboardInterrupt:
            print("\n\nKeyboard interrupt - stopping listener...")
            manager.stop()

        print("\n[OK] Test complete")

    else:
        print("\n[X] Failed to start hotkey listener!")
