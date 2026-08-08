"""Defeat the Evil Wizard command-line entry point.

The implementation lives in the game package; imports are re-exported here for
compatibility with the original assignment script.
"""

from game.app import create_character, main
from game.audio import enter_battle, play_main, play_title, play_victory
from game.characters import Archer, Character, EvilWizard, Mage, Paladin, Warrior
from game.combat import battle

__all__ = [
    "Archer",
    "Character",
    "EvilWizard",
    "Mage",
    "Paladin",
    "Warrior",
    "battle",
    "create_character",
    "enter_battle",
    "main",
    "play_main",
    "play_title",
    "play_victory",
]


if __name__ == "__main__":
    main()
