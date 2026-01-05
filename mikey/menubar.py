"""macOS menu bar application."""

import threading
from pathlib import Path
from typing import TYPE_CHECKING

import rumps

if TYPE_CHECKING:
    from .main import Mikey

# Icon paths
_RESOURCES = Path(__file__).parent / "resources"
ICON_READY = str(_RESOURCES / "mic.png")
ICON_RECORDING = str(_RESOURCES / "mic_recording.png")
ICON_PROCESSING = str(_RESOURCES / "processing.png")


class MikeyMenuBar(rumps.App):
    """Menu bar application for Mikey."""

    def __init__(self, mikey: "Mikey"):
        super().__init__(
            name="Mikey",
            icon=ICON_READY,
            template=True,  # Makes it adapt to light/dark mode
            quit_button=None,  # We'll add our own
        )
        self._mikey = mikey
        self._is_recording = False
        self._setup_menu()

    def _setup_menu(self) -> None:
        """Set up the menu items."""
        self._status_item = rumps.MenuItem("Status: Ready", callback=None)
        self._dictation_item = rumps.MenuItem("Start Dictation", callback=self._toggle_dictation)
        self._note_item = rumps.MenuItem("Save Note", callback=self._save_note)

        self.menu = [
            self._status_item,
            None,  # Separator
            self._dictation_item,
            self._note_item,
            None,  # Separator
            rumps.MenuItem("Open Notes Folder", callback=self._open_notes),
            None,  # Separator
            rumps.MenuItem("Quit Mikey", callback=self._quit),
        ]

    def set_recording(self, recording: bool) -> None:
        """Update the UI to reflect recording state."""
        self._is_recording = recording
        if recording:
            self.icon = ICON_RECORDING
            self._status_item.title = "Status: Recording..."
            self._dictation_item.title = "Stop Dictation"
            self._note_item.title = "Stop & Save as Note"
        else:
            self.icon = ICON_READY
            self._status_item.title = "Status: Ready"
            self._dictation_item.title = "Start Dictation"
            self._note_item.title = "Save Note"

    def set_processing(self, processing: bool) -> None:
        """Update the UI to reflect processing state."""
        if processing:
            self.icon = ICON_PROCESSING
            self._status_item.title = "Status: Processing..."
        else:
            self.icon = ICON_READY
            self._status_item.title = "Status: Ready"

    def set_status(self, status: str) -> None:
        """Update the status text."""
        self._status_item.title = f"Status: {status}"

    def _toggle_dictation(self, _: rumps.MenuItem) -> None:
        """Toggle dictation from menu."""
        threading.Thread(target=self._mikey.toggle_dictation, daemon=True).start()

    def _save_note(self, _: rumps.MenuItem) -> None:
        """Start/stop note recording from menu."""
        if self._is_recording:
            # Stop and save as note
            threading.Thread(target=self._mikey.stop_and_save_note, daemon=True).start()
        else:
            # Start note recording
            threading.Thread(target=self._mikey.start_note, daemon=True).start()

    def _open_notes(self, _: rumps.MenuItem) -> None:
        """Open the notes folder in Finder."""
        import subprocess

        notes_dir = self._mikey._config.notes_directory
        notes_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(["open", str(notes_dir)])

    def _quit(self, _: rumps.MenuItem) -> None:
        """Quit the application."""
        self._mikey.stop()
        rumps.quit_application()
