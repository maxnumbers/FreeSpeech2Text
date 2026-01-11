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
from src.utils.clipboard import ClipboardManager
from src.utils.hotkey_manager import HotkeyManager
from src.utils.config import Config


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
        self.config = None
        self.hotkey_manager = None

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
        """Handle record button press - toggle recording."""
        if not self.recording:
            # Start recording
            try:
                if self.recorder.start_recording(device_id=self.selected_device):
                    self.recording = True
                    self.record_button.text = 'Stop Recording'
                    self.record_button.background_color = self.record_color
                    self.transcribe_button.disabled = True
                    self.device_spinner.disabled = True
                    self.update_status("Recording... Speak now!")

                    # Schedule duration updates
                    self.update_recording_duration()
                else:
                    self.update_status("Error: Failed to start recording!")

            except Exception as e:
                self.update_status(f"Error: {str(e)}")
                print(f"Recording error: {e}")

        else:
            # Stop recording
            try:
                self.recorded_audio = self.recorder.stop_recording()

                if self.recorded_audio is not None:
                    duration = len(self.recorded_audio) / self.recorder.sample_rate
                    self.recording = False
                    self.record_button.text = 'Record'
                    self.record_button.background_color = self.button_color
                    self.transcribe_button.disabled = False
                    self.device_spinner.disabled = False
                    self.update_status(f"Recording stopped ({duration:.1f}s). Click 'Transcribe' to process.")
                else:
                    self.update_status("Error: No audio data recorded!")
                    self.recording = False
                    self.record_button.text = 'Record'
                    self.record_button.background_color = self.button_color
                    self.device_spinner.disabled = False

            except Exception as e:
                self.update_status(f"Error stopping recording: {str(e)}")
                print(f"Stop recording error: {e}")
                self.recording = False
                self.record_button.text = 'Record'
                self.record_button.background_color = self.button_color

    def update_recording_duration(self):
        """Update recording duration display."""
        if self.recording and self.recorder:
            duration = self.recorder.get_duration()
            self.update_status(f"Recording... {duration:.1f}s")
            # Schedule next update in 0.5 seconds
            Clock.schedule_once(lambda dt: self.update_recording_duration(), 0.5)

    def on_transcribe_button(self, instance):
        """Handle transcribe button press - load model and transcribe."""
        if self.recorded_audio is None:
            self.update_status("Error: No audio to transcribe!")
            return

        # Disable buttons during transcription
        self.transcribe_button.disabled = True
        self.record_button.disabled = True

        # Load model if not already loaded
        if self.model_manager is None or not self.model_manager.is_loaded():
            self.update_status("Loading AI model (first run: ~800MB download)...")

            def load_model_async():
                """Load model in background."""
                try:
                    # Detect device
                    device_type, device_name, memory_gb = GPUDetector.detect_device()

                    # Create model manager if needed
                    if self.model_manager is None:
                        self.model_manager = ModelManager()

                    # Load model
                    def progress_cb(message):
                        Clock.schedule_once(lambda dt: self.update_status(f"Model: {message}"), 0)

                    model = self.model_manager.load_model(
                        device=device_type,
                        progress_callback=progress_cb
                    )

                    if model:
                        # Model loaded successfully - create transcriber
                        self.transcriber = Transcriber(
                            self.model_manager,
                            callback=self.on_transcription_complete
                        )

                        # Start transcription
                        Clock.schedule_once(lambda dt: self.start_transcription(), 0)
                    else:
                        # Model loading failed
                        Clock.schedule_once(lambda dt: self.on_model_load_error("Model loading failed"), 0)

                except Exception as e:
                    error_msg = str(e)
                    print(f"Model load error: {e}")
                    Clock.schedule_once(lambda dt: self.on_model_load_error(error_msg), 0)

            # Run in background thread
            from threading import Thread
            Thread(target=load_model_async, daemon=True).start()

        else:
            # Model already loaded - transcribe directly
            self.start_transcription()

    def start_transcription(self):
        """Start transcription with loaded model."""
        self.update_status("Transcribing...")

        if self.transcriber:
            self.transcriber.transcribe_async(
                self.recorded_audio,
                self.recorder.sample_rate
            )
        else:
            self.update_status("Error: Transcriber not initialized!")
            self.transcribe_button.disabled = False
            self.record_button.disabled = False

    def on_model_load_error(self, error_message):
        """Handle model loading error."""
        self.update_status(f"Error loading model: {error_message}")
        self.transcribe_button.disabled = False
        self.record_button.disabled = False

        # Show error in text area
        self.text_input.text = f"Model Loading Error:\n\n{error_message}\n\nPlease check:\n- Internet connection\n- Disk space (2GB required)\n- Python dependencies installed"

    def on_transcription_complete(self, text, success, error=None):
        """Handle transcription completion (called from worker thread)."""
        def update_ui():
            """Update UI on main thread."""
            if success:
                # Update text area
                self.text_input.text = text

                # Enable copy button
                self.copy_button.disabled = False

                # Auto-copy if enabled
                auto_copy = self.config.get('clipboard', 'auto_copy', default=True) if self.config else True

                if auto_copy and text:
                    if ClipboardManager.copy_text(text):
                        words = len(text.split())
                        self.update_status(f"Transcription complete ({words} words) - Copied to clipboard!")
                    else:
                        words = len(text.split())
                        self.update_status(f"Transcription complete ({words} words)")
                else:
                    words = len(text.split())
                    self.update_status(f"Transcription complete ({words} words)")

            else:
                # Show error
                self.update_status(f"Transcription failed: {error}")
                self.text_input.text = f"Transcription Error:\n\n{error}"

            # Re-enable buttons
            self.transcribe_button.disabled = False
            self.record_button.disabled = False

        # Schedule UI update on main thread
        Clock.schedule_once(lambda dt: update_ui(), 0)

    def on_copy_button(self, instance):
        """Handle copy button press - copy text to clipboard."""
        text = self.text_input.text

        if not text:
            self.update_status("Nothing to copy!")
            return

        if ClipboardManager.copy_text(text):
            words = len(text.split())
            self.update_status(f"Copied {words} words to clipboard!")
        else:
            self.update_status("Error: Failed to copy to clipboard!")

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

        # Load configuration
        try:
            self.config = Config()
            self.config.load()
        except Exception as e:
            print(f"Error loading config: {e}")

        # Initialize hotkey manager
        try:
            self.hotkey_manager = HotkeyManager()

            # Register hotkeys from config
            transcribe_hotkey = self.config.get('hotkeys', 'transcribe', default='<ctrl>+<shift>+r') if self.config else '<ctrl>+<shift>+r'
            record_hotkey = self.config.get('hotkeys', 'record_toggle', default='<ctrl>+<shift>+t') if self.config else '<ctrl>+<shift>+t'

            self.hotkey_manager.register_hotkey(transcribe_hotkey, self.on_hotkey_transcribe)
            self.hotkey_manager.register_hotkey(record_hotkey, self.on_hotkey_record)

            # Start listener
            if self.hotkey_manager.start():
                print(f"Global hotkeys enabled:")
                print(f"  {transcribe_hotkey} - Transcribe")
                print(f"  {record_hotkey} - Toggle recording")
            else:
                print("Warning: Failed to start hotkey listener")

        except Exception as e:
            print(f"Error initializing hotkeys: {e}")

    def on_hotkey_transcribe(self):
        """Handle transcribe hotkey (global)."""
        # Must schedule on main thread
        Clock.schedule_once(lambda dt: self._trigger_transcribe(), 0)

    def _trigger_transcribe(self):
        """Trigger transcription (main thread)."""
        if not self.transcribe_button.disabled:
            self.on_transcribe_button(None)

    def on_hotkey_record(self):
        """Handle record toggle hotkey (global)."""
        # Must schedule on main thread
        Clock.schedule_once(lambda dt: self._trigger_record(), 0)

    def _trigger_record(self):
        """Trigger record toggle (main thread)."""
        if not self.record_button.disabled or self.recording:
            self.on_record_button(None)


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

    def on_stop(self):
        """Called when application is closing."""
        # Stop hotkey listener
        if self.main_window.hotkey_manager:
            try:
                self.main_window.hotkey_manager.stop()
                print("Hotkey listener stopped")
            except Exception as e:
                print(f"Error stopping hotkey listener: {e}")

        # Unload model to free memory
        if self.main_window.model_manager:
            try:
                self.main_window.model_manager.unload_model()
            except Exception as e:
                print(f"Error unloading model: {e}")

        return True


# Run application
if __name__ == '__main__':
    FreeSpeechApp().run()
