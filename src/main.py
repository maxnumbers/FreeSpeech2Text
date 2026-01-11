"""
FreeSpeech2Text - Main entry point.

A local speech-to-text application using NVIDIA Parakeet model.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.ui.app import FreeSpeechApp


def main():
    """Main application entry point."""
    try:
        # Run Kivy application
        FreeSpeechApp().run()

    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
