"""Note management functionality."""

from datetime import datetime
from pathlib import Path

from .config import get_config


class NoteManager:
    """Manages saving transcriptions as notes."""

    def __init__(self):
        self._config = get_config()

    def save(self, transcription: str) -> Path:
        """Save a transcription as a note.

        Returns the path to the saved note file.
        """
        # Ensure notes directory exists
        notes_dir = self._config.notes_directory
        notes_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now()
        filename = timestamp.strftime("%Y-%m-%d_%H-%M-%S.md")
        filepath = notes_dir / filename

        # Format the note content
        template = self._config.get("notes.template", "# Voice Note - {date}\n\n{transcription}\n")
        content = template.format(
            date=timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            transcription=transcription,
        )

        # Write the note
        filepath.write_text(content)

        return filepath

    def get_notes_directory(self) -> Path:
        """Get the notes directory path."""
        return self._config.notes_directory


# Global note manager instance
_note_manager: NoteManager | None = None


def get_note_manager() -> NoteManager:
    """Get the global note manager instance."""
    global _note_manager
    if _note_manager is None:
        _note_manager = NoteManager()
    return _note_manager
