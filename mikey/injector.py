"""Text injection into active application."""

import time

import pyautogui


class TextInjector:
    """Injects text into the currently focused text field."""

    def __init__(self):
        # Configure pyautogui for speed
        pyautogui.PAUSE = 0.0  # No pause between actions
        pyautogui.MINIMUM_DURATION = 0.0  # No minimum duration
        pyautogui.FAILSAFE = True

    def inject(self, text: str) -> None:
        """Type text into the active text field.

        Uses pyautogui to simulate keyboard input, which works
        in any application with a focused text field.
        """
        if not text:
            return

        # Small delay to ensure focus is stable
        time.sleep(0.1)

        # Type word by word via clipboard for speed with typing effect
        import subprocess
        words = text.split(' ')
        for i, word in enumerate(words):
            if i > 0:
                word = ' ' + word
            subprocess.run(["pbcopy"], input=word.encode("utf-8"), check=True)
            pyautogui.hotkey("command", "v")
            time.sleep(0.02)  # 20ms delay between words

    def _is_ascii(self, text: str) -> bool:
        """Check if text contains only ASCII characters."""
        try:
            text.encode("ascii")
            return True
        except UnicodeEncodeError:
            return False

    def _inject_via_clipboard(self, text: str) -> None:
        """Inject text via clipboard for unicode support."""
        import subprocess

        # Save current clipboard
        try:
            original = subprocess.run(
                ["pbpaste"],
                capture_output=True,
                text=True,
            ).stdout
        except Exception:
            original = ""

        # Copy text to clipboard
        subprocess.run(
            ["pbcopy"],
            input=text.encode("utf-8"),
            check=True,
        )

        # Paste (Cmd+V)
        pyautogui.hotkey("command", "v")

        # Small delay then restore clipboard
        time.sleep(0.1)
        try:
            subprocess.run(
                ["pbcopy"],
                input=original.encode("utf-8"),
                check=True,
            )
        except Exception:
            pass


# Global injector instance
_injector: TextInjector | None = None


def get_injector() -> TextInjector:
    """Get the global injector instance."""
    global _injector
    if _injector is None:
        _injector = TextInjector()
    return _injector
