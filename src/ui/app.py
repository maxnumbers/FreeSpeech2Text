"""
Improved Kivy application for FreeSpeech2Text with better UX.
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.progressbar import ProgressBar
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import get_color_from_hex
from kivy.graphics import Color, Rectangle
import sys
import os
from threading import Thread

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


class LoadingScreen(BoxLayout):
    """Loading screen shown during initial setup."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 50
        self.spacing = 20

        # Colors
        self.bg_color = get_color_from_hex('#1E1E1E')
        self.fg_color = get_color_from_hex('#FFFFFF')
        self.accent_color = get_color_from_hex('#007ACC')

        # Title
        title = Label(
            text='FreeSpeech2Text',
            font_size='32sp',
            size_hint_y=None,
            height=50,
            color=self.accent_color
        )

        # Status label
        self.status_label = Label(
            text='Initializing...',
            font_size='18sp',
            size_hint_y=None,
            height=40,
            color=self.fg_color
        )

        # Progress bar
        self.progress = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=30
        )

        # Detail label
        self.detail_label = Label(
            text='',
            font_size='14sp',
            size_hint_y=None,
            height=30,
            color=get_color_from_hex('#AAAAAA')
        )

        # Spacers (need two separate widgets)
        spacer_top = Widget()
        spacer_bottom = Widget()

        self.add_widget(spacer_top)
        self.add_widget(title)
        self.add_widget(self.status_label)
        self.add_widget(self.progress)
        self.add_widget(self.detail_label)
        self.add_widget(spacer_bottom)

    def update_status(self, message, detail='', progress=None):
        """Update loading screen status."""
        self.status_label.text = message
        self.detail_label.text = detail
        if progress is not None:
            self.progress.value = progress


class AudioLevelIndicator(Widget):
    """Visual audio level indicator."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.level = 0.0
        self.size_hint_y = None
        self.height = 20

        with self.canvas:
            # Background
            Color(0.18, 0.18, 0.18, 1)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)

            # Level indicator (green)
            Color(0.2, 0.8, 0.2, 1)
            self.level_rect = Rectangle(pos=self.pos, size=(0, self.height))

        self.bind(pos=self.update_graphics, size=self.update_graphics)

    def update_graphics(self, *args):
        """Update graphics when widget is resized."""
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        self.update_level(self.level)

    def update_level(self, level):
        """Update audio level (0.0 to 1.0)."""
        self.level = max(0.0, min(1.0, level))
        width = self.width * self.level
        self.level_rect.pos = self.pos
        self.level_rect.size = (width, self.height)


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
        self.success_color = get_color_from_hex('#27AE60')

        # State
        self.audio_devices = []
        self.selected_device = None
        self.recorder = None
        self.model_manager = None
        self.transcriber = None
        self.recorded_audio = None
        self.transcribing = False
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

        self.gpu_indicator = Label(
            text='',
            size_hint_x=0.2,
            halign='right',
            valign='middle',
            color=self.accent_color,
            font_size='12sp'
        )
        self.gpu_indicator.bind(size=self.gpu_indicator.setter('text_size'))

        top_bar.add_widget(device_label)
        top_bar.add_widget(self.device_spinner)
        top_bar.add_widget(self.gpu_indicator)

        # Audio level indicator
        audio_level_box = BoxLayout(size_hint_y=None, height=30, spacing=10)
        audio_level_label = Label(
            text='Audio Level:',
            size_hint_x=0.2,
            color=self.fg_color,
            font_size='12sp'
        )
        self.audio_level = AudioLevelIndicator(size_hint_x=0.8)
        audio_level_box.add_widget(audio_level_label)
        audio_level_box.add_widget(self.audio_level)

        # Main transcription button
        self.transcribe_button = Button(
            text='Start Transcription',
            size_hint_y=None,
            height=60,
            background_color=self.accent_color,
            color=self.fg_color,
            font_size='18sp',
            disabled=True
        )
        self.transcribe_button.bind(on_press=self.on_transcribe_button)

        # Processing indicator
        self.processing_bar = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=10
        )
        self.processing_bar.opacity = 0  # Hidden by default

        # Text area label and input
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
            hint_text='Transcribed text will appear here after you speak...',
            multiline=True,
            background_color=self.button_color,
            foreground_color=self.fg_color,
            cursor_color=self.accent_color
        )

        # Bottom bar with copy button and status
        bottom_bar = BoxLayout(size_hint_y=None, height=50, spacing=10)

        self.copy_button = Button(
            text='Copy to Clipboard',
            size_hint_x=0.25,
            background_color=self.button_color,
            color=self.fg_color,
            disabled=True
        )
        self.copy_button.bind(on_press=self.on_copy_button)

        self.status_label = Label(
            text='Ready',
            size_hint_x=0.75,
            halign='left',
            valign='middle',
            color=self.fg_color
        )
        self.status_label.bind(size=self.status_label.setter('text_size'))

        bottom_bar.add_widget(self.copy_button)
        bottom_bar.add_widget(self.status_label)

        # Add all widgets
        self.add_widget(top_bar)
        self.add_widget(audio_level_box)
        self.add_widget(self.transcribe_button)
        self.add_widget(self.processing_bar)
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

    def on_transcribe_button(self, instance):
        """Handle transcribe button - start/stop transcription."""
        if not self.transcribing:
            # Start transcription (record + transcribe)
            self.start_transcription()
        else:
            # Stop recording and trigger transcription
            self.stop_and_transcribe()

    def start_transcription(self):
        """Start recording for transcription."""
        try:
            if self.recorder.start_recording(device_id=self.selected_device):
                self.transcribing = True
                self.transcribe_button.text = 'Stop Transcription'
                self.transcribe_button.background_color = self.record_color
                self.device_spinner.disabled = True
                self.update_status("Recording... Speak now!")
                self.show_processing(True)

                # Start audio level monitoring
                self.monitor_audio_level()
            else:
                self.update_status("Error: Failed to start recording!")

        except Exception as e:
            self.update_status(f"Error: {str(e)}")
            print(f"Recording error: {e}")

    def stop_and_transcribe(self):
        """Stop recording and automatically transcribe."""
        try:
            self.recorded_audio = self.recorder.stop_recording()

            if self.recorded_audio is not None:
                duration = len(self.recorded_audio) / self.recorder.sample_rate
                self.transcribing = False
                self.transcribe_button.text = 'Start Transcription'
                self.transcribe_button.background_color = self.accent_color
                self.transcribe_button.disabled = True  # Disable during transcription
                self.device_spinner.disabled = False
                self.update_status(f"Processing {duration:.1f}s of audio...")

                # Reset audio level
                self.audio_level.update_level(0)

                # Automatically start transcription
                self.process_transcription()
            else:
                self.update_status("Error: No audio data recorded!")
                self.transcribing = False
                self.transcribe_button.text = 'Start Transcription'
                self.transcribe_button.background_color = self.accent_color
                self.transcribe_button.disabled = False
                self.show_processing(False)

        except Exception as e:
            self.update_status(f"Error: {str(e)}")
            print(f"Stop recording error: {e}")
            self.transcribing = False
            self.transcribe_button.text = 'Start Transcription'
            self.transcribe_button.background_color = self.accent_color
            self.transcribe_button.disabled = False
            self.show_processing(False)

    def monitor_audio_level(self):
        """Monitor and display audio level during recording."""
        if self.transcribing and self.recorder and self.recorder.is_recording():
            try:
                # Get current audio level from recorder
                level = self.recorder.get_current_level()
                self.audio_level.update_level(level)
            except Exception as e:
                pass

            # Schedule next update
            Clock.schedule_once(lambda dt: self.monitor_audio_level(), 0.1)

    def process_transcription(self):
        """Process transcription with loaded model."""
        self.update_status("Transcribing...")
        self.animate_processing()

        if self.transcriber:
            self.transcriber.transcribe_async(
                self.recorded_audio,
                self.recorder.sample_rate
            )
        else:
            self.update_status("Error: Transcriber not initialized!")
            self.transcribe_button.disabled = False
            self.show_processing(False)

    def show_processing(self, show):
        """Show/hide processing indicator."""
        self.processing_bar.opacity = 1 if show else 0
        if not show:
            self.processing_bar.value = 0

    def animate_processing(self):
        """Animate processing bar."""
        if self.processing_bar.opacity > 0 and self.transcribe_button.disabled:
            # Increment progress (loop around)
            self.processing_bar.value = (self.processing_bar.value + 2) % 100
            Clock.schedule_once(lambda dt: self.animate_processing(), 0.05)

    def on_transcription_complete(self, text, success, error=None):
        """Handle transcription completion."""
        def update_ui():
            if success:
                self.text_input.text = text
                self.copy_button.disabled = False

                # Auto-copy if enabled
                auto_copy = self.config.get('clipboard', 'auto_copy', default=True) if self.config else True

                if auto_copy and text:
                    if ClipboardManager.copy_text(text):
                        words = len(text.split())
                        self.update_status(f"[OK] Transcription complete ({words} words) - Copied to clipboard!")
                    else:
                        words = len(text.split())
                        self.update_status(f"[OK] Transcription complete ({words} words)")
                else:
                    words = len(text.split())
                    self.update_status(f"[OK] Transcription complete ({words} words)")
            else:
                self.update_status(f"[X] Transcription failed: {error}")
                self.text_input.text = f"Transcription Error:\n\n{error}"

            # Re-enable button
            self.transcribe_button.disabled = False
            self.show_processing(False)

        Clock.schedule_once(lambda dt: update_ui(), 0)

    def on_copy_button(self, instance):
        """Handle copy button press."""
        text = self.text_input.text

        if not text:
            self.update_status("Nothing to copy!")
            return

        if ClipboardManager.copy_text(text):
            words = len(text.split())
            self.update_status(f"[OK] Copied {words} words to clipboard!")
        else:
            self.update_status("[X] Failed to copy to clipboard!")

    def update_status(self, message):
        """Update status label."""
        self.status_label.text = message

    def initialize_components(self):
        """Initialize audio devices and components."""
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

                default = DeviceManager.get_default_device()
                if default:
                    self.device_spinner.text = default['name']
                    self.selected_device = default['id']
                else:
                    self.device_spinner.text = device_names[0]
                    self.selected_device = self.audio_devices[0]['id']

                self.update_status(f"Ready - Found {len(self.audio_devices)} audio device(s)")
            else:
                self.device_spinner.text = 'No devices found'
                self.update_status("Error: No audio input devices found!")
                self.transcribe_button.disabled = True

        except Exception as e:
            self.device_spinner.text = 'Error loading devices'
            self.update_status(f"Error: {str(e)}")
            self.transcribe_button.disabled = True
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

        # Initialize hotkeys
        try:
            self.hotkey_manager = HotkeyManager()

            transcribe_hotkey = self.config.get('hotkeys', 'transcribe', default='<ctrl>+<shift>+r') if self.config else '<ctrl>+<shift>+r'
            record_hotkey = self.config.get('hotkeys', 'record_toggle', default='<ctrl>+<shift>+t') if self.config else '<ctrl>+<shift>+t'

            self.hotkey_manager.register_hotkey(transcribe_hotkey, self.on_hotkey_transcribe)
            self.hotkey_manager.register_hotkey(record_hotkey, self.on_hotkey_record)

            if self.hotkey_manager.start():
                print(f"Global hotkeys enabled: {transcribe_hotkey}, {record_hotkey}")
        except Exception as e:
            print(f"Error initializing hotkeys: {e}")

    def on_hotkey_transcribe(self):
        """Handle transcribe hotkey."""
        Clock.schedule_once(lambda dt: self._trigger_transcribe(), 0)

    def _trigger_transcribe(self):
        """Trigger transcription from hotkey."""
        if not self.transcribe_button.disabled or self.transcribing:
            self.on_transcribe_button(None)

    def on_hotkey_record(self):
        """Handle record toggle hotkey."""
        Clock.schedule_once(lambda dt: self._trigger_record(), 0)

    def _trigger_record(self):
        """Trigger record from hotkey."""
        if not self.transcribe_button.disabled or self.transcribing:
            self.on_transcribe_button(None)


class FreeSpeechApp(App):
    """Main Kivy application."""

    def build(self):
        """Build the application."""
        self.title = 'FreeSpeech2Text'
        Window.size = (800, 600)
        Window.clearcolor = get_color_from_hex('#1E1E1E')

        # Create loading screen
        self.loading_screen = LoadingScreen()
        self.main_window = None

        return self.loading_screen

    def on_start(self):
        """Called when application starts."""
        # Start initialization in background
        Thread(target=self.initialize_app, daemon=True).start()

    def initialize_app(self):
        """Initialize application (runs in background)."""
        try:
            # Step 1: Detect device
            Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                "Detecting hardware...", "Checking for GPU/CPU", 10
            ), 0)

            device_type, device_name, memory_gb = GPUDetector.detect_device()

            # Step 2: Check model
            Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                "Checking AI model...", f"Using {device_name}", 30
            ), 0)

            model_manager = ModelManager()
            model_cached = model_manager._is_model_cached("nvidia/parakeet-tdt-0.6b-v2")

            # Step 3: Load model if not cached
            if not model_cached:
                Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                    "Downloading AI model...", "First run: ~800MB download", 40
                ), 0)

                def progress_cb(message):
                    Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                        "Downloading AI model...", message, 50
                    ), 0)

                model = model_manager.load_model(device=device_type, progress_callback=progress_cb)

                if not model:
                    raise Exception("Model loading failed")

                Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                    "Model downloaded!", "Initializing application...", 90
                ), 0)
            else:
                # Model cached, load it
                Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                    "Loading AI model...", "Found cached model", 50
                ), 0)

                model = model_manager.load_model(device=device_type)

                if not model:
                    raise Exception("Model loading failed")

                Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                    "Model loaded!", "Initializing application...", 90
                ), 0)

            # Step 4: Create main window
            Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                "Finalizing setup...", "Almost ready", 95
            ), 0)

            # Switch to main window
            Clock.schedule_once(lambda dt: self.show_main_window(model_manager), 0.5)

        except Exception as e:
            error_msg = str(e)
            print(f"Initialization error: {e}")
            Clock.schedule_once(lambda dt: self.loading_screen.update_status(
                "Error during setup", f"Error: {error_msg}", 0
            ), 0)

    def show_main_window(self, model_manager):
        """Switch from loading screen to main window."""
        try:
            self.loading_screen.update_status("Ready!", "Starting application...", 100)

            # Create main window
            self.main_window = MainWindow()
            self.main_window.model_manager = model_manager

            # Create transcriber
            self.main_window.transcriber = Transcriber(
                model_manager,
                callback=self.main_window.on_transcription_complete
            )

            # Initialize components
            self.main_window.initialize_components()

            # Enable transcribe button
            self.main_window.transcribe_button.disabled = False

            # Switch root widget
            self.root_window.remove_widget(self.loading_screen)
            self.root_window.add_widget(self.main_window)

            print("[OK] Application ready!")

        except Exception as e:
            print(f"Error showing main window: {e}")

    def on_stop(self):
        """Called when application is closing."""
        if self.main_window and self.main_window.hotkey_manager:
            try:
                self.main_window.hotkey_manager.stop()
            except Exception as e:
                print(f"Error stopping hotkeys: {e}")

        if self.main_window and self.main_window.model_manager:
            try:
                self.main_window.model_manager.unload_model()
            except Exception as e:
                print(f"Error unloading model: {e}")

        return True


if __name__ == '__main__':
    FreeSpeechApp().run()
