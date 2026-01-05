# Mikey

macOS menu bar app for system-wide voice dictation using OpenAI Whisper.

## Architecture

```
mikey/
├── main.py       # Mikey class orchestrates all components, entry point
├── menubar.py    # MikeyMenuBar - rumps-based menu bar UI
├── hotkeys.py    # HotkeyListener - double-tap Cmd detection via pynput
├── recorder.py   # Audio recording with sounddevice
├── transcriber.py# OpenAI Whisper API integration
├── injector.py   # Types text into active app via pyautogui
├── notes.py      # Saves transcriptions as markdown files
├── config.py     # YAML config + .env loading
└── resources/    # Menu bar icons
```

## Key Patterns

- **Double-tap detection**: `hotkeys.py` tracks Cmd key press/release timing (300ms window)
- **Threading**: Recording, transcription, and injection run in daemon threads to keep UI responsive
- **State sync**: `HotkeyListener.set_recording_state()` keeps hotkey handler in sync with actual recording state

## Commands

```bash
# Run the app
mikey

# Install in dev mode
pip install -e .
```

## Config Locations

Checked in order:
1. `./config.yaml`
2. `~/.config/mikey/config.yaml`
3. `~/.mikey.yaml`

Environment variables loaded from:
1. `./.env`
2. `~/.config/mikey/.env`

## Dependencies

- `rumps` - macOS menu bar
- `pynput` - global hotkey listening
- `sounddevice` - audio recording
- `openai` - Whisper transcription
- `pyautogui` - text injection
