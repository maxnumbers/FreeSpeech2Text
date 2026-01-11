# FreeSpeech2Text

A local speech-to-text desktop application using NVIDIA's Parakeet model with a modern Kivy UI.

## Features

- **High-Accuracy Transcription**: Uses NVIDIA Parakeet-TDT-0.6B-V2 (#1 on Hugging Face ASR leaderboard)
- **Simple 2-Click Workflow**: Click to start speaking, click to stop and auto-transcribe
- **Audio Level Indicator**: Real-time visual feedback confirms microphone is working
- **Smart Loading Screen**: Clear setup progress with automatic model download on first run
- **GPU Acceleration**: Automatic NVIDIA GPU detection with CPU fallback
- **Visual Processing Feedback**: Animated progress bar shows when transcription is active
- **Modern Dark UI**: Clean, professional Kivy-based interface
- **Microphone Selection**: Support for any desktop microphone with device dropdown
- **Editable Transcriptions**: Edit transcribed text before copying
- **Auto-Copy**: Automatically copies transcription to clipboard (configurable)
- **Global Hotkeys**: Control transcription even when app is not focused (Ctrl+Shift+R)
- **Portable**: No admin installation required, runs from anywhere

## System Requirements

### Minimum Requirements
- **OS**: Windows 10 or later (64-bit)
- **RAM**: 4GB (2GB minimum for model)
- **Storage**: 2GB free space (for model cache)
- **Audio**: Any microphone input device

### Optional (for GPU Acceleration)
- **GPU**: NVIDIA GPU with 2GB+ VRAM (Ampere, Blackwell, Hopper, or Volta architecture)
- **CUDA**: Compatible NVIDIA drivers (CUDA 11.8+)

## Installation

### Option 1: From Source (Development)

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/FreeSpeech2Text.git
   cd FreeSpeech2Text
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python src/main.py
   ```

### Option 2: Portable Executable (Coming Soon)

Download the latest release from the [Releases page](https://github.com/yourusername/FreeSpeech2Text/releases).

1. Extract the ZIP file to any location
2. Run `FreeSpeech2Text.exe`
3. No installation or admin rights required

## Usage

### First Run

On the first run, you'll see a **loading screen** while the application:
1. Detects your GPU/CPU hardware
2. Downloads the NVIDIA Parakeet model (~800MB, one-time download)
3. Loads the model into memory
4. Initializes all components

The model is cached at `%USERPROFILE%\.freespeech2text\models\` for faster subsequent launches.

### Quick Start (Simple 2-Click Workflow)

1. **Select Microphone**: Choose your input device from the dropdown
2. **Start Transcription**:
   - Click "Start Transcription" button (turns red while recording)
   - Watch the **audio level indicator** to confirm your mic is working
   - Speak clearly into the microphone
   - Click "Stop Transcription" when done
3. **Automatic Processing**: Transcription happens automatically when you stop
4. **Done!** Your text appears and is automatically copied to clipboard

### Features During Use

**Audio Level Indicator** (green bar):
- Shows real-time microphone input level
- Helps verify your mic is working and not muted
- Updates smoothly while recording

**Processing Indicator** (animated bar):
- Colorful progress bar shows when transcription is active
- Easy to see at a glance when processing

**Status Messages**:
- Clear feedback with checkmarks (✓) for success
- Error messages (✗) if something goes wrong
- Real-time status updates

### Editing & Copying

- **Auto-Copy**: Transcription automatically copied to clipboard (configurable)
- **Manual Copy**: Click "Copy to Clipboard" button after editing
- **Editable Text**: Modify transcription directly in the text area

### Keyboard Shortcuts (Global Hotkeys)

These work even when the app is not focused:

- **Ctrl+Shift+R**: Start/stop transcription
- **Ctrl+Shift+T**: Start/stop transcription (same as above)
- **Ctrl+C**: Copy text (within app only)

## Configuration

Edit `config.yaml` to customize settings:

```yaml
audio:
  sample_rate: 16000
  channels: 1
  default_device: null  # System default

model:
  name: "nvidia/parakeet-tdt-0.6b-v2"
  cache_dir: "~/.freespeech2text/models"

clipboard:
  auto_copy: true

hotkeys:
  transcribe: "<ctrl>+<shift>+r"
  record_toggle: "<ctrl>+<shift>+t"
```

## Development

### Project Structure

```
FreeSpeech2Text/
├── src/
│   ├── main.py                 # Application entry point
│   ├── ui/                     # Kivy UI components
│   ├── audio/                  # Audio recording logic
│   ├── transcription/          # Model management & transcription
│   └── utils/                  # Clipboard, hotkeys, config
├── tests/                      # Unit tests
├── requirements.txt            # Dependencies
└── config.yaml                 # Configuration
```

### Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

### Building from Source

```bash
pip install -r requirements-dev.txt
python build_exe.py
```

The executable will be in `dist/FreeSpeech2Text/`.

## Troubleshooting

### Model Download Fails
- Check internet connection
- Ensure 2GB free disk space
- Try downloading manually to `%USERPROFILE%\.freespeech2text\models\`

### GPU Not Detected
- Update NVIDIA drivers to latest version
- Verify CUDA installation: `nvidia-smi`
- Application will automatically fall back to CPU mode

### Microphone Not Working
- Check Windows microphone permissions
- Test microphone in Windows Sound Settings
- Try selecting a different device from the dropdown

### Antivirus Flags Executable
- This is a false positive
- Add exception for FreeSpeech2Text.exe
- Source code available for verification

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Acknowledgments

- **NVIDIA NeMo**: For the Parakeet ASR models
- **Hugging Face**: For model hosting and community
- **Kivy**: For the cross-platform UI framework

## Current Status

**In Development** - Milestone 1 Complete ✓

- [x] Project structure and setup
- [x] GPU detection with CPU fallback
- [ ] Audio recording module
- [ ] Model integration
- [ ] Kivy UI
- [ ] Full integration
- [ ] Packaging

## Support

For issues, questions, or feature requests, please open an issue on [GitHub Issues](https://github.com/yourusername/FreeSpeech2Text/issues).
