"""Optional music playback for title, journey, battle, and victory scenes."""

import os
from pathlib import Path


MUSIC_DIR = Path(__file__).resolve().parents[1] / "music"
_FALSE_VALUES = {"0", "false", "no", "off"}
_enabled = os.getenv("WIZARD_MUSIC", "1").strip().lower() not in _FALSE_VALUES
_pygame = None
_ready = False
_warning_shown = False


def _warn_once(message):
    global _warning_shown
    if not _warning_shown:
        print(f"[Music disabled: {message}]")
        _warning_shown = True


def initialize():
    """Initialize the mixer on first use; return whether music is available."""
    global _pygame, _ready
    if not _enabled:
        return False
    if _ready:
        return True

    try:
        import pygame

        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.music.set_volume(0.8)
        _pygame = pygame
        _ready = True
        return True
    except Exception as error:
        _warn_once(str(error))
        return False


def _play(filename, volume, fade_ms=0):
    global _ready
    if not initialize():
        return False

    try:
        _pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))
        _pygame.mixer.music.load(str(MUSIC_DIR / filename))
        _pygame.mixer.music.play(loops=-1, fade_ms=fade_ms)
        return True
    except Exception as error:
        _ready = False
        _warn_once(str(error))
        return False


def play_title():
    return _play("ambient.mp3", volume=1.0)


def play_main():
    return _play("echoes-in-the-rain.mp3", volume=0.8)


def enter_battle(crossfade_ms=3000):
    return _play("battle_loop.mp3", volume=0.7, fade_ms=crossfade_ms)


def play_victory(crossfade_ms=1500):
    return _play("victory.mp3", volume=0.7, fade_ms=crossfade_ms)


def stop():
    """Stop the current music track without shutting down the mixer."""
    if _ready and _pygame is not None:
        _pygame.mixer.music.stop()


def shutdown():
    """Stop playback and release the mixer when it was initialized."""
    global _ready
    if _pygame is None:
        return
    try:
        _pygame.mixer.music.stop()
        _pygame.mixer.quit()
    except Exception:
        pass
    finally:
        _ready = False
