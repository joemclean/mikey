"""Configuration management for Mikey."""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

# Load .env file from current directory or home config
_env_locations = [
    Path.cwd() / ".env",
    Path.home() / ".config" / "mikey" / ".env",
]
for _env_path in _env_locations:
    if _env_path.exists():
        load_dotenv(_env_path)
        break


DEFAULT_CONFIG = {
    "hotkeys": {
        "dictate_hold": "cmd+shift+d",
        "dictate_toggle": "cmd+shift+t",
        "note": "cmd+shift+n",
    },
    "notes": {
        "directory": "~/Documents/VoiceNotes",
        "template": "# Voice Note - {date}\n\n{transcription}\n",
    },
    "audio": {
        "sample_rate": 16000,
        "channels": 1,
    },
    "feedback": {
        "sound_on_start": True,
        "sound_on_stop": True,
    },
}


class Config:
    """Application configuration."""

    def __init__(self, config_path: str | None = None):
        self._config = DEFAULT_CONFIG.copy()
        self._config_path = config_path or self._find_config_path()
        self._load()

    def _find_config_path(self) -> Path:
        """Find the config file in standard locations."""
        locations = [
            Path.cwd() / "config.yaml",
            Path.home() / ".config" / "mikey" / "config.yaml",
            Path.home() / ".mikey.yaml",
        ]
        for loc in locations:
            if loc.exists():
                return loc
        return locations[0]

    def _load(self) -> None:
        """Load configuration from file."""
        if self._config_path and Path(self._config_path).exists():
            with open(self._config_path) as f:
                file_config = yaml.safe_load(f) or {}
                self._merge_config(self._config, file_config)

    def _merge_config(self, base: dict, override: dict) -> None:
        """Recursively merge override into base."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value using dot notation (e.g., 'audio.sample_rate')."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    @property
    def openai_api_key(self) -> str | None:
        """Get OpenAI API key from config or environment."""
        return self._config.get("openai_api_key") or os.environ.get("OPENAI_API_KEY")

    @property
    def notes_directory(self) -> Path:
        """Get the notes directory path."""
        return Path(self.get("notes.directory", "~/Documents/VoiceNotes")).expanduser()

    @property
    def sample_rate(self) -> int:
        """Get audio sample rate."""
        return self.get("audio.sample_rate", 16000)

    @property
    def channels(self) -> int:
        """Get audio channels."""
        return self.get("audio.channels", 1)


# Global config instance
_config: Config | None = None


def get_config() -> Config:
    """Get the global config instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config
