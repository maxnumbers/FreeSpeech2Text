# FreeSpeech2Text

A local speech-to-text desktop application using NVIDIA's Parakeet model with a modern Kivy UI.

## Features

- **High-Accuracy Transcription**: Uses NVIDIA Parakeet-TDT-0.6B-V2 (#1 on Hugging Face ASR leaderboard)
- **GPU Acceleration**: Automatic NVIDIA GPU detection with CPU fallback
- **Modern UI**: Clean, professional Kivy-based interface
- **Microphone Selection**: Support for any desktop microphone
- **Editable Transcriptions**: Edit transcribed text before copying
- **Auto-Copy**: Automatically copies transcription to clipboard
- **Global Hotkeys**: Control transcription even when app is not focused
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

On the first run, the application will download the NVIDIA Parakeet model (~800MB). This is a one-time download that will be cached locally at `%USERPROFILE%\.freespeech2text\models\`.

### Recording & Transcribing

1. **Select Microphone**: Choose your input device from the dropdown
2. **Record Audio**:
   - Click the "Record" button (turns red while recording)
   - Speak clearly into the microphone
   - Click "Record" again to stop
3. **Transcribe**: Click "Transcribe" to process the audio
4. **Edit**: Modify the transcription text if needed
5. **Copy**: Use the "Copy" button or auto-copy feature

### Keyboard Shortcuts

- **Ctrl+Shift+R**: Start/stop transcription (global hotkey)
- **Ctrl+Shift+T**: Toggle recording (global hotkey)
- **Ctrl+C**: Copy text (within app)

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
