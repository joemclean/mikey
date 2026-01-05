"""Whisper API transcription client."""

from pathlib import Path

from openai import OpenAI

from .config import get_config


class Transcriber:
    """Handles transcription via OpenAI Whisper API."""

    def __init__(self):
        self._config = get_config()
        self._client: OpenAI | None = None

    def _get_client(self) -> OpenAI:
        """Get or create the OpenAI client."""
        if self._client is None:
            api_key = self._config.openai_api_key
            if not api_key:
                raise ValueError(
                    "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
                    "or add openai_api_key to config.yaml"
                )
            self._client = OpenAI(api_key=api_key)
        return self._client

    def transcribe(self, audio_path: Path) -> str:
        """Transcribe audio file to text."""
        client = self._get_client()

        with open(audio_path, "rb") as audio_file:
            response = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text",
            )

        return response.strip() if isinstance(response, str) else str(response).strip()

    def transcribe_bytes(self, audio_bytes: bytes, filename: str = "audio.wav") -> str:
        """Transcribe audio bytes to text."""
        client = self._get_client()

        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=(filename, audio_bytes, "audio/wav"),
            response_format="text",
        )

        return response.strip() if isinstance(response, str) else str(response).strip()


# Global transcriber instance
_transcriber: Transcriber | None = None


def get_transcriber() -> Transcriber:
    """Get the global transcriber instance."""
    global _transcriber
    if _transcriber is None:
        _transcriber = Transcriber()
    return _transcriber
