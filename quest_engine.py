"""Compatibility wrapper for the quest engine now housed in game.quest."""

from game.quest import *  # noqa: F401,F403
from game.quest import main_demo


if __name__ == "__main__":
    main_demo()
