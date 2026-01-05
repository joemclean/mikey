"""Main entry point and orchestration for Mikey."""

import os
import subprocess
import sys
import threading
from pathlib import Path

from .config import Config, get_config
from .hotkeys import HotkeyAction, HotkeyListener
from .injector import get_injector
from .notes import get_note_manager
from .recorder import get_recorder
from .transcriber import get_transcriber


class Mikey:
    """Main application class that orchestrates all components."""

    def __init__(self):
        self._config = get_config()
        self._recorder = get_recorder()
        self._transcriber = get_transcriber()
        self._injector = get_injector()
        self._note_manager = get_note_manager()

        self._hotkey_listener = HotkeyListener(self._on_hotkey)
        self._menubar = None

        self._toggle_recording = False
        self._note_mode = False
        self._lock = threading.Lock()

    def start(self) -> None:
        """Start the application."""
        # Configure hotkeys
        self._hotkey_listener.configure(
            dictate_hold=self._config.get("hotkeys.dictate_hold", "cmd+shift+d"),
            dictate_toggle=self._config.get("hotkeys.dictate_toggle", "cmd+shift+t"),
            note=self._config.get("hotkeys.note", "cmd+shift+n"),
        )

        # Start hotkey listener
        self._hotkey_listener.start()

        # Import here to avoid circular import
        from .menubar import MikeyMenuBar

        # Create and run menu bar app (this blocks)
        self._menubar = MikeyMenuBar(self)
        self._menubar.run()

    def stop(self) -> None:
        """Stop the application."""
        self._hotkey_listener.stop()
        if self._recorder.is_recording:
            self._recorder.stop()

    def _on_hotkey(self, action: HotkeyAction) -> None:
        """Handle hotkey actions."""
        if action == HotkeyAction.DICTATE_HOLD_START:
            threading.Thread(target=self._start_recording, daemon=True).start()
        elif action == HotkeyAction.DICTATE_HOLD_STOP:
            threading.Thread(target=self._stop_and_transcribe, daemon=True).start()
        elif action == HotkeyAction.DICTATE_TOGGLE:
            threading.Thread(target=self.toggle_dictation, daemon=True).start()
        elif action == HotkeyAction.NOTE:
            threading.Thread(target=self.start_note, daemon=True).start()

    def _start_recording(self) -> None:
        """Start recording audio."""
        with self._lock:
            if self._recorder.is_recording:
                return
            self._recorder.start()
            self._play_sound("start")
            self._hotkey_listener.set_recording_state(True)
            if self._menubar:
                self._menubar.set_recording(True)

    def _stop_and_transcribe(self, save_as_note: bool = False) -> None:
        """Stop recording and transcribe."""
        with self._lock:
            if not self._recorder.is_recording:
                return

            self._play_sound("stop")

            # Get the audio
            audio_path = self._recorder.stop_to_file()

            if self._menubar:
                self._menubar.set_recording(False)
                self._menubar.set_processing(True)

        if not audio_path:
            if self._menubar:
                self._menubar.set_processing(False)
                self._menubar.set_status("No audio recorded")
            return

        try:
            # Transcribe
            text = self._transcriber.transcribe(audio_path)

            if not text:
                if self._menubar:
                    self._menubar.set_processing(False)
                    self._menubar.set_status("No speech detected")
                return

            if save_as_note or self._note_mode:
                # Save as note
                note_path = self._note_manager.save(text)
                if self._menubar:
                    self._menubar.set_processing(False)
                    self._menubar.set_status(f"Saved: {note_path.name}")
                # Show notification
                self._notify("Note Saved", f"Saved to {note_path.name}")
            else:
                # Inject into active app
                self._injector.inject(text)
                if self._menubar:
                    self._menubar.set_processing(False)
                    self._menubar.set_status("Ready")

        except Exception as e:
            if self._menubar:
                self._menubar.set_processing(False)
                self._menubar.set_status(f"Error: {e}")
        finally:
            # Clean up temp file
            if audio_path and audio_path.exists():
                audio_path.unlink()
            self._note_mode = False
            # Sync hotkey listener state
            self._hotkey_listener.set_recording_state(False)

    def toggle_dictation(self) -> None:
        """Toggle dictation on/off."""
        with self._lock:
            self._toggle_recording = not self._toggle_recording

        if self._toggle_recording:
            self._start_recording()
        else:
            self._stop_and_transcribe()

    def start_note(self) -> None:
        """Start recording for a note."""
        with self._lock:
            if self._recorder.is_recording:
                # If already recording, save current as note
                self._note_mode = True
                self._toggle_recording = False

        if self._note_mode:
            self._stop_and_transcribe(save_as_note=True)
        else:
            # Start new note recording
            self._note_mode = True
            self._toggle_recording = True
            self._start_recording()

    def stop_and_save_note(self) -> None:
        """Stop current recording and save as note (for menu bar)."""
        with self._lock:
            self._note_mode = True
            self._toggle_recording = False
        self._stop_and_transcribe(save_as_note=True)

    def _play_sound(self, sound_type: str) -> None:
        """Play feedback sound."""
        if not self._config.get(f"feedback.sound_on_{sound_type}", True):
            return

        # Use macOS system sounds
        sounds = {
            "start": "/System/Library/Sounds/Pop.aiff",
            "stop": "/System/Library/Sounds/Blow.aiff",
        }
        sound_path = sounds.get(sound_type)
        if sound_path and Path(sound_path).exists():
            subprocess.Popen(
                ["afplay", sound_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

    def _notify(self, title: str, message: str) -> None:
        """Show a macOS notification."""
        subprocess.run(
            [
                "osascript",
                "-e",
                f'display notification "{message}" with title "{title}"',
            ],
            capture_output=True,
        )


def main():
    """Main entry point."""
    # Check for API key
    config = get_config()
    if not config.openai_api_key:
        print("Error: OpenAI API key not found.")
        print("Set the OPENAI_API_KEY environment variable or add it to config.yaml")
        sys.exit(1)

    print("Starting Mikey...")
    print(f"Hotkeys:")
    print(f"  Hold to dictate: {config.get('hotkeys.dictate_hold')}")
    print(f"  Toggle dictate:  {config.get('hotkeys.dictate_toggle')}")
    print(f"  Save note:       {config.get('hotkeys.note')}")
    print(f"Notes directory:   {config.notes_directory}")
    print()
    print("Mikey is running in the menu bar. Press Ctrl+C to quit.")

    app = Mikey()
    try:
        app.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
        app.stop()


if __name__ == "__main__":
    main()
