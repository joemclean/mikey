"""Audio recording functionality."""

import io
import tempfile
import threading
from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.io import wavfile

from .config import get_config


class AudioRecorder:
    """Records audio from the microphone."""

    def __init__(self):
        self._config = get_config()
        self._recording = False
        self._audio_data: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._lock = threading.Lock()

    def start(self) -> None:
        """Start recording audio."""
        with self._lock:
            if self._recording:
                return

            self._audio_data = []
            self._recording = True

            self._stream = sd.InputStream(
                samplerate=self._config.sample_rate,
                channels=self._config.channels,
                dtype=np.float32,
                callback=self._audio_callback,
            )
            self._stream.start()

    def stop(self) -> bytes:
        """Stop recording and return the audio as WAV bytes."""
        with self._lock:
            if not self._recording:
                return b""

            self._recording = False
            if self._stream:
                self._stream.stop()
                self._stream.close()
                self._stream = None

            if not self._audio_data:
                return b""

            # Concatenate all recorded chunks
            audio = np.concatenate(self._audio_data, axis=0)

            # Convert to 16-bit PCM
            audio_int16 = (audio * 32767).astype(np.int16)

            # Write to WAV bytes
            buffer = io.BytesIO()
            wavfile.write(buffer, self._config.sample_rate, audio_int16)
            return buffer.getvalue()

    def stop_to_file(self) -> Path | None:
        """Stop recording and save to a temporary file. Returns the file path."""
        audio_bytes = self.stop()
        if not audio_bytes:
            return None

        # Create a temporary file
        fd, path = tempfile.mkstemp(suffix=".wav")
        with open(fd, "wb") as f:
            f.write(audio_bytes)
        return Path(path)

    def _audio_callback(
        self,
        indata: np.ndarray,
        frames: int,
        time_info: dict,
        status: sd.CallbackFlags,
    ) -> None:
        """Callback for audio stream."""
        if self._recording:
            self._audio_data.append(indata.copy())

    @property
    def is_recording(self) -> bool:
        """Check if currently recording."""
        return self._recording


# Global recorder instance
_recorder: AudioRecorder | None = None


def get_recorder() -> AudioRecorder:
    """Get the global recorder instance."""
    global _recorder
    if _recorder is None:
        _recorder = AudioRecorder()
    return _recorder
