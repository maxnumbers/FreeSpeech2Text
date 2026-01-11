"""
Main Kivy application for FreeSpeech2Text.
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import get_color_from_hex
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.audio.device_manager import DeviceManager
from src.audio.recorder import AudioRecorder
from src.transcription.gpu_detector import GPUDetector
from src.transcription.model_manager import ModelManager
from src.transcription.transcriber import Transcriber


class MainWindow(BoxLayout):
    """Main application window."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 10
        self.spacing = 10

        # Dark theme colors
        self.bg_color = get_color_from_hex('#1E1E1E')
        self.fg_color = get_color_from_hex('#FFFFFF')
        self.accent_color = get_color_from_hex('#007ACC')
        self.button_color = get_color_from_hex('#2D2D30')
        self.record_color = get_color_from_hex('#E74C3C')

        # Initialize components
        self.audio_devices = []
        self.selected_device = None
        self.recorder = None
        self.model_manager = None
        self.transcriber = None
        self.recorded_audio = None
        self.recording = False

        # Build UI
        self.build_ui()

    def build_ui(self):
        """Build the user interface."""

        # Top bar with device selector
        top_bar = BoxLayout(size_hint_y=None, height=50, spacing=10)

        device_label = Label(
            text='Microphone:',
            size_hint_x=0.2,
            color=self.fg_color
        )

        self.device_spinner = Spinner(
            text='Loading devices...',
            size_hint_x=0.6,
            background_color=self.button_color,
            color=self.fg_color
        )
        self.device_spinner.bind(text=self.on_device_selected)

        self.device_info_label = Label(
            text='',
            size_hint_x=0.2,
            color=self.accent_color,
            font_size='12sp'
        )

        top_bar.add_widget(device_label)
        top_bar.add_widget(self.device_spinner)
        top_bar.add_widget(self.device_info_label)

        # Control buttons
        control_bar = BoxLayout(size_hint_y=None, height=60, spacing=10)

        self.record_button = Button(
            text='Record',
            size_hint_x=0.5,
            background_color=self.button_color,
            color=self.fg_color,
            disabled=False
        )
        self.record_button.bind(on_press=self.on_record_button)

        self.transcribe_button = Button(
            text='Transcribe',
            size_hint_x=0.5,
            background_color=self.accent_color,
            color=self.fg_color,
            disabled=True
        )
        self.transcribe_button.bind(on_press=self.on_transcribe_button)

        control_bar.add_widget(self.record_button)
        control_bar.add_widget(self.transcribe_button)

        # Text area
        text_area_label = Label(
            text='Transcribed Text:',
            size_hint_y=None,
            height=30,
            halign='left',
            valign='middle',
            color=self.fg_color
        )
        text_area_label.bind(size=text_area_label.setter('text_size'))

        self.text_input = TextInput(
            hint_text='Transcribed text will appear here...',
            multiline=True,
            background_color=self.button_color,
            foreground_color=self.fg_color,
            cursor_color=self.accent_color
        )

        # Bottom bar with copy button and status
        bottom_bar = BoxLayout(size_hint_y=None, height=50, spacing=10)

        self.copy_button = Button(
            text='Copy to Clipboard',
            size_hint_x=0.3,
            background_color=self.button_color,
            color=self.fg_color,
            disabled=True
        )
        self.copy_button.bind(on_press=self.on_copy_button)

        self.status_label = Label(
            text='Ready',
            size_hint_x=0.5,
            halign='left',
            valign='middle',
            color=self.fg_color
        )
        self.status_label.bind(size=self.status_label.setter('text_size'))

        self.gpu_indicator = Label(
            text='',
            size_hint_x=0.2,
            halign='right',
            valign='middle',
            color=self.accent_color,
            font_size='12sp'
        )
        self.gpu_indicator.bind(size=self.gpu_indicator.setter('text_size'))

        bottom_bar.add_widget(self.copy_button)
        bottom_bar.add_widget(self.status_label)
        bottom_bar.add_widget(self.gpu_indicator)

        # Add all widgets to main layout
        self.add_widget(top_bar)
        self.add_widget(control_bar)
        self.add_widget(text_area_label)
        self.add_widget(self.text_input)
        self.add_widget(bottom_bar)

    def on_device_selected(self, spinner, text):
        """Handle device selection."""
        for device in self.audio_devices:
            if device['name'] == text:
                self.selected_device = device['id']
                self.update_status(f"Selected: {text}")
                break

    def on_record_button(self, instance):
        """Handle record button press (stub for now)."""
        self.update_status("Record button clicked (not yet implemented)")

    def on_transcribe_button(self, instance):
        """Handle transcribe button press (stub for now)."""
        self.update_status("Transcribe button clicked (not yet implemented)")

    def on_copy_button(self, instance):
        """Handle copy button press (stub for now)."""
        self.update_status("Copy button clicked (not yet implemented)")

    def update_status(self, message):
        """Update status label."""
        self.status_label.text = message

    def initialize_components(self):
        """Initialize audio devices and components (called after UI is ready)."""
        # Detect GPU/CPU
        try:
            device_info = GPUDetector.get_device_info()
            self.gpu_indicator.text = device_info
        except Exception as e:
            self.gpu_indicator.text = "Device: Unknown"
            print(f"Error detecting device: {e}")

        # Load audio devices
        try:
            self.audio_devices = DeviceManager.get_input_devices()

            if self.audio_devices:
                device_names = [dev['name'] for dev in self.audio_devices]
                self.device_spinner.values = device_names

                # Select default device
                default = DeviceManager.get_default_device()
                if default:
                    self.device_spinner.text = default['name']
                    self.selected_device = default['id']
                else:
                    self.device_spinner.text = device_names[0]
                    self.selected_device = self.audio_devices[0]['id']

                self.update_status(f"Found {len(self.audio_devices)} audio device(s)")
            else:
                self.device_spinner.text = 'No devices found'
                self.update_status("Error: No audio input devices found!")
                self.record_button.disabled = True

        except Exception as e:
            self.device_spinner.text = 'Error loading devices'
            self.update_status(f"Error: {str(e)}")
            self.record_button.disabled = True
            print(f"Error loading devices: {e}")

        # Initialize recorder
        try:
            self.recorder = AudioRecorder(sample_rate=16000, channels=1)
        except Exception as e:
            self.update_status(f"Error initializing recorder: {str(e)}")
            print(f"Error initializing recorder: {e}")


class FreeSpeechApp(App):
    """Main Kivy application."""

    def build(self):
        """Build the application."""
        self.title = 'FreeSpeech2Text'

        # Set window size
        Window.size = (800, 600)
        Window.clearcolor = get_color_from_hex('#1E1E1E')

        # Create main window
        self.main_window = MainWindow()

        return self.main_window

    def on_start(self):
        """Called when application starts."""
        # Initialize components after UI is ready
        Clock.schedule_once(lambda dt: self.main_window.initialize_components(), 0.1)


# Run application
if __name__ == '__main__':
    FreeSpeechApp().run()
