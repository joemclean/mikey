"""Global hotkey handling with double-tap support."""

import threading
import time
from enum import Enum, auto
from typing import Callable

from pynput import keyboard


class HotkeyAction(Enum):
    """Types of hotkey actions."""

    DICTATE_HOLD_START = auto()
    DICTATE_HOLD_STOP = auto()
    DICTATE_TOGGLE = auto()
    NOTE = auto()


class HotkeyListener:
    """Listens for global hotkeys with double-tap detection."""

    # Time window for double-tap detection (seconds)
    DOUBLE_TAP_WINDOW = 0.3

    def __init__(self, callback: Callable[[HotkeyAction], None]):
        self._callback = callback
        self._listener: keyboard.Listener | None = None
        self._lock = threading.Lock()

        # Double-tap tracking
        self._last_cmd_release: float = 0
        self._last_cmd_press: float = 0
        self._cmd_pressed = False
        self._shift_pressed = False

        # Recording state
        self._is_recording = False

    def configure(self, **kwargs) -> None:
        """Configure hotkeys (kept for API compatibility)."""
        pass

    def start(self) -> None:
        """Start listening for hotkeys."""
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
        )
        self._listener.start()

    def stop(self) -> None:
        """Stop listening for hotkeys."""
        if self._listener:
            self._listener.stop()
            self._listener = None

    def set_recording_state(self, is_recording: bool) -> None:
        """Set the recording state (for syncing with main app)."""
        with self._lock:
            self._is_recording = is_recording

    def _is_cmd_key(self, key: keyboard.Key | keyboard.KeyCode) -> bool:
        """Check if the key is a Command key."""
        return isinstance(key, keyboard.Key) and key in (
            keyboard.Key.cmd,
            keyboard.Key.cmd_l,
            keyboard.Key.cmd_r,
        )

    def _is_shift_key(self, key: keyboard.Key | keyboard.KeyCode) -> bool:
        """Check if the key is a Shift key."""
        return isinstance(key, keyboard.Key) and key in (
            keyboard.Key.shift,
            keyboard.Key.shift_l,
            keyboard.Key.shift_r,
        )

    def _on_press(self, key: keyboard.Key | keyboard.KeyCode) -> None:
        """Handle key press."""
        with self._lock:
            if self._is_cmd_key(key):
                self._cmd_pressed = True
                self._last_cmd_press = time.time()
            elif self._is_shift_key(key):
                self._shift_pressed = True

    def _on_release(self, key: keyboard.Key | keyboard.KeyCode) -> None:
        """Handle key release."""
        with self._lock:
            if self._is_shift_key(key):
                self._shift_pressed = False
                return

            if not self._is_cmd_key(key):
                return

            self._cmd_pressed = False
            now = time.time()

            # Check if this is a quick tap (not held down)
            tap_duration = now - self._last_cmd_press
            if tap_duration > self.DOUBLE_TAP_WINDOW:
                # Cmd was held too long, not a tap
                self._last_cmd_release = 0
                return

            # Check for double-tap
            time_since_last = now - self._last_cmd_release
            self._last_cmd_release = now

            if time_since_last < self.DOUBLE_TAP_WINDOW:
                # Double-tap detected!
                if self._is_recording:
                    # Stop recording
                    self._callback(HotkeyAction.DICTATE_HOLD_STOP)
                else:
                    # Start recording
                    if self._shift_pressed:
                        self._callback(HotkeyAction.NOTE)
                    else:
                        self._callback(HotkeyAction.DICTATE_HOLD_START)

                # Reset to prevent triple-tap
                self._last_cmd_release = 0
