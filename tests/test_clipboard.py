"""
Unit tests for clipboard module.
"""

import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.clipboard import ClipboardManager


class TestClipboardManager:
    """Test cases for ClipboardManager class."""

    @patch('src.utils.clipboard.pyperclip.copy')
    def test_copy_text_success(self, mock_copy):
        """Test copying text to clipboard."""
        test_text = "Hello, world!"

        result = ClipboardManager.copy_text(test_text)

        assert result is True
        mock_copy.assert_called_once_with(test_text)

    def test_copy_empty_string(self):
        """Test copying empty string returns False."""
        result = ClipboardManager.copy_text("")

        assert result is False

    def test_copy_none(self):
        """Test copying None returns False."""
        result = ClipboardManager.copy_text(None)

        assert result is False

    @patch('src.utils.clipboard.pyperclip.copy')
    def test_copy_text_error(self, mock_copy):
        """Test error handling during copy."""
        mock_copy.side_effect = Exception("Clipboard error")

        result = ClipboardManager.copy_text("test")

        assert result is False

    @patch('src.utils.clipboard.pyperclip.paste')
    def test_get_text_success(self, mock_paste):
        """Test getting text from clipboard."""
        expected_text = "Clipboard content"
        mock_paste.return_value = expected_text

        result = ClipboardManager.get_text()

        assert result == expected_text
        mock_paste.assert_called_once()

    @patch('src.utils.clipboard.pyperclip.paste')
    def test_get_text_error(self, mock_paste):
        """Test error handling during paste."""
        mock_paste.side_effect = Exception("Clipboard error")

        result = ClipboardManager.get_text()

        assert result == ""


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
