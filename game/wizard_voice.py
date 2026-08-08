"""Tunable configuration for the Evil Wizard's layered introduction voice."""

from game.narration import speak_layered


# Edit these settings; both the game and tools/wizard_voice_demo.py use them.
TEXT = "[[pbas 11]] Who DARES enter myyyyyy doe-minion"
RATE = 15
MAX_DURATION = 5.3
VOICES = [
    # "Tessa",
    # "Daniel",
    # "Rishi",
    # "Fred",
    # "Thomas",
    # "Zusana",
    # "Wobble",
    # "Daniel",
    # "Ralph",
    "Whisper",
    "Whisper",
    "Whisper",
    "Whisper",
    "Whisper",
    "Whisper",
    "Cellos",
    "Zarvox",
    "Organ"
]


def play():
    return speak_layered(
        TEXT,
        voices=VOICES,
        rate=RATE,
        max_duration=MAX_DURATION,
    )
