"""
Clipboard manager for FreeSpeech2Text.
Handles copying text to system clipboard.
"""

import pyperclip


class ClipboardManager:
    """Manages clipboard operations."""

    @staticmethod
    def copy_text(text):
        """
        Copy text to system clipboard.

        Args:
            text (str): Text to copy

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not text:
                return False

            pyperclip.copy(text)
            return True

        except Exception as e:
            print(f"Error copying to clipboard: {e}")
            return False

    @staticmethod
    def get_text():
        """
        Get text from system clipboard.

        Returns:
            str: Clipboard text, or empty string on error
        """
        try:
            return pyperclip.paste()

        except Exception as e:
            print(f"Error reading from clipboard: {e}")
            return ""


# CLI test functionality
if __name__ == '__main__':
    print("FreeSpeech2Text - Clipboard Manager Test")
    print("=" * 60)

    # Test copying
    test_text = "Hello from FreeSpeech2Text!"
    print(f"\nTest text: \"{test_text}\"")

    print("\nCopying to clipboard...")
    success = ClipboardManager.copy_text(test_text)

    if success:
        print("[OK] Copy successful!")

        # Test reading back
        print("\nReading from clipboard...")
        retrieved_text = ClipboardManager.get_text()

        if retrieved_text == test_text:
            print(f"[OK] Retrieved text matches: \"{retrieved_text}\"")
        else:
            print(f"[X] Retrieved text differs: \"{retrieved_text}\"")
    else:
        print("[X] Copy failed!")

    # Test with empty string
    print("\nTesting empty string...")
    success = ClipboardManager.copy_text("")
    print(f"Empty string copy: {'[OK] Handled correctly' if not success else '[X] Should have failed'}")
