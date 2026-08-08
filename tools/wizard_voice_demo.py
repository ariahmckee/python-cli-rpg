"""Standalone playground for tuning the Evil Wizard's layered voice."""

from pathlib import Path
import sys


# Allow this file to run directly as: python tools/wizard_voice_demo.py
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from game.wizard_voice import MAX_DURATION, RATE, TEXT, VOICES, play  # noqa: E402


def main():
    print("Evil Wizard voice playground")
    print(f"Text: {TEXT}")
    print(f"Rate: {RATE}")
    print(f"Maximum duration: {MAX_DURATION} seconds")
    print(f"Voices ({len(VOICES)}): {', '.join(VOICES)}")

    while True:
        command = input("\nPress Enter to play, or type q to quit: ").strip().lower()
        if command == "q":
            return
        play()


if __name__ == "__main__":
    main()
