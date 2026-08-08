"""Optional, lazily initialized text-to-speech narration."""

import os
import shutil
import subprocess
import sys
import time


_FALSE_VALUES = {"0", "false", "no", "off"}
_enabled = os.getenv("WIZARD_NARRATION", "1").strip().lower() not in _FALSE_VALUES
_voice_preference = os.getenv("WIZARD_VOICE", "Tessa").strip().casefold()
_rate_multiplier = 0.90
_engine = None
_ready = False
_warning_shown = False
_WIZARD_VOICES = (
    "Tessa",
    "Daniel",
    "Rishi",
    "Fred",
    "Bad News",
    "Cellos",
    "Whisper",
    "Zarvox",
)


def _warn_once(message):
    global _warning_shown
    if not _warning_shown:
        print(f"[Narration disabled: {message}]")
        _warning_shown = True


def initialize():
    """Initialize speech on first use; return whether narration is available."""
    global _engine, _ready
    if not _enabled:
        return False
    if _ready:
        return True

    try:
        import pyttsx3

        engine = pyttsx3.init()
        current_rate = engine.getProperty("rate")
        if isinstance(current_rate, (int, float)):
            engine.setProperty("rate", max(1, round(current_rate * _rate_multiplier)))

        if _voice_preference:
            voices = engine.getProperty("voices") or []
            match = next(
                (
                    voice
                    for voice in voices
                    if _voice_preference in getattr(voice, "name", "").casefold()
                    or _voice_preference in getattr(voice, "id", "").casefold()
                ),
                None,
            )
            if match is not None:
                engine.setProperty("voice", match.id)

        _engine = engine
        _ready = True
        return True
    except Exception as error:
        _warn_once(str(error))
        return False


def speak(text):
    """Speak text in a fresh engine session for reliable repeated narration."""
    global _engine, _ready
    if not text or not initialize():
        return False
    try:
        _engine.say(text)
        _engine.runAndWait()
        return True
    except Exception as error:
        _warn_once(str(error))
        return False
    finally:
        if _engine is not None:
            try:
                _engine.stop()
            except Exception:
                pass
        _engine = None
        _ready = False


def speak_layered(text, voices=_WIZARD_VOICES, rate=160, max_duration=None):
    """Speak with a simultaneous macOS voice chorus, with normal fallback."""
    if not text or not _enabled:
        return False

    say_command = shutil.which("say") if sys.platform == "darwin" else None
    if not say_command:
        return speak(text)

    processes = []
    try:
        for voice in voices:
            processes.append(
                subprocess.Popen(
                    [say_command, "-v", voice, "-r", str(rate), text],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            )
        if max_duration is None:
            results = [process.wait() for process in processes]
            timed_out = False
        else:
            deadline = time.monotonic() + max(0, max_duration)
            results = []
            timed_out = False
            for process in processes:
                remaining = max(0, deadline - time.monotonic())
                try:
                    results.append(process.wait(timeout=remaining))
                except subprocess.TimeoutExpired:
                    timed_out = True
                    break
        return timed_out or any(result == 0 for result in results) or speak(text)
    except Exception:
        return speak(text)
    finally:
        unfinished = []
        for process in processes:
            if process.poll() is None:
                process.terminate()
                unfinished.append(process)
        for process in unfinished:
            try:
                process.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def shutdown():
    """Stop queued speech if the engine was initialized."""
    global _ready
    if _engine is not None:
        try:
            _engine.stop()
        except Exception:
            pass
    _ready = False
