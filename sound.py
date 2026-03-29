from __future__ import annotations

import os

from aqt import mw

SOUNDS_DIR = os.path.join(os.path.dirname(__file__), "resources", "sounds")


def _get_config() -> dict:
    return mw.addonManager.getConfig(__name__) or {}


def play_sound(event_key: str) -> None:
    """Play the .mp3 matching event_key, falling back to *_default if available.

    Silently does nothing if:
    - sounds_enabled is False in config
    - no matching file exists
    - Qt Multimedia is unavailable
    """
    cfg = _get_config()
    if not cfg.get("sounds_enabled", True):
        return

    path = _resolve_sound(event_key)
    if path is None:
        return

    try:
        _play(path)
    except Exception:
        # Never crash Anki over a sound
        pass


def _resolve_sound(event_key: str) -> str | None:
    """Return the path to the sound file for event_key, or None if not found.

    Resolution order:
      1. resources/sounds/<event_key>.mp3
      2. resources/sounds/<prefix>_default.mp3  (e.g. milestone_default)
    """
    direct = os.path.join(SOUNDS_DIR, f"{event_key}.mp3")
    if os.path.isfile(direct):
        return direct

    # Try a default for the event family (e.g. milestone_25 → milestone_default)
    if "_" in event_key:
        prefix = event_key.rsplit("_", 1)[0]
        default = os.path.join(SOUNDS_DIR, f"{prefix}_default.mp3")
        if os.path.isfile(default):
            return default

    return None


def _play(path: str) -> None:
    """Internal: play path using Qt Multimedia. Keeps a reference on mw to prevent GC."""
    from aqt.qt import QAudioOutput, QMediaPlayer, QUrl  # Qt6 / Anki 2.1.55+

    player = QMediaPlayer(mw)
    audio_output = QAudioOutput(mw)
    player.setAudioOutput(audio_output)
    player.setSource(QUrl.fromLocalFile(path))
    player.play()

    # Keep references alive until playback finishes
    mw._banki_player = player          # type: ignore[attr-defined]
    mw._banki_audio_output = audio_output  # type: ignore[attr-defined]
