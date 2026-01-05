# Mikey

A macOS menu bar app for system-wide voice dictation. Double-tap Cmd, speak, and your transcribed text is automatically typed into any application.

## Features

- **Double-tap to dictate**: Double-tap Cmd to start recording, double-tap again to stop and transcribe
- **Voice notes**: Hold Shift while double-tapping Cmd to save as a markdown note
- **Menu bar integration**: Lives in your menu bar with status indicators
- **Audio feedback**: System sounds indicate recording start/stop

## Requirements

- macOS
- Python 3.9+
- OpenAI API key (for Whisper transcription)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/mikey.git
   cd mikey
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the package:
   ```bash
   pip install -e .
   ```

4. Set up your OpenAI API key:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your API key:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

## Usage

Run the app:
```bash
mikey
```

Mikey will appear in your menu bar.

| Hotkey | Action |
|--------|--------|
| Double-tap `Cmd` | Start/stop dictation |
| Double-tap `Cmd` + `Shift` | Start/stop voice note (saves to file) |

## Configuration

Create a `config.yaml` in the project directory or `~/.config/mikey/config.yaml`:

```yaml
notes:
  directory: ~/Documents/VoiceNotes
  template: |
    # Voice Note - {date}

    {transcription}

audio:
  sample_rate: 16000
  channels: 1

feedback:
  sound_on_start: true
  sound_on_stop: true
```

## macOS Permissions

On first run, macOS will prompt you to grant permissions for:

- **Accessibility**: Required for global hotkeys and text injection
- **Microphone**: Required for audio recording

Go to System Settings > Privacy & Security to enable these if needed.

## License

MIT
