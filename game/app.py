"""Top-level game orchestration."""

from game.audio import play_main, play_title, shutdown as shutdown_audio, stop as stop_music
from game.characters import Archer, EvilWizard, Mage, Paladin, Warrior
from game.combat import battle
from game.quest import run_quest
from game.narration import shutdown as shutdown_narration, speak
from game.terminal_art import choose_art, show_scene, show_title
from game.theme import DARK_GREY, GOLD, RED, RETRO_BLUE, RETRO_GREEN
from game.ui import clear, print_panel
from game.wizard_voice import play as play_wizard_voice


WELCOME_NARRATIVE = (
    "The Dark Wizard has poisoned the roads and bent the wild places to his "
    "will. Beyond them, his tower waits beneath a sunless sky. Choose your "
    "champion, cross the shifting realm, and end his dominion."
)

CASTLE_ARRIVAL_NARRATIVE = (
    "You have reached the Evil Wizard's castle. The final gate stands open. "
    "Your enemy is waiting."
)


def create_character():
    print_panel([
        "Choose your character class:", "", " 1. Warrior", " 2. Mage",
        " 3. Archer", " 4. Paladin",
    ])

    class_choice = input("\nEnter the number of your class choice: ")
    name = input("\nEnter your character's name: ")

    character_classes = {
        "1": Warrior,
        "2": Mage,
        "3": Archer,
        "4": Paladin,
    }
    character_class = character_classes.get(class_choice)
    if character_class is None:
        print("Invalid choice. Defaulting to Warrior.")
        character_class = Warrior
    return character_class(name)


def _run_game():
    play_title()

    print("\n" * 11)
    show_title(
        "title_sigil.txt",
        overlay_file="title_text.txt",
        art_color=RED,
        overlay_color=DARK_GREY,
        delay=0.003,
    )
    input("Press Enter to continue ")
    clear()

    show_scene(
        choose_art("cottage_*.txt"),
        text=(
            "A SHADOW FALLS ACROSS THE REALM\n\n"
            "The Dark Wizard has poisoned the roads and bent the wild places\n"
            "to his will. Beyond them, his tower waits beneath a sunless sky.\n"
            "Choose your champion, cross the shifting realm, and end his dominion."
        ),
        text_pos=(8, 12),
        text_color=RETRO_GREEN,
    )
    speak(WELCOME_NARRATIVE)
    input("Press Enter to choose your champion ")
    clear()

    player = create_character()
    clear()
    show_scene(
        player.profile_image,
        text=player.name,
        text_pos=(30, 12),
        text_color=RETRO_GREEN,
    )
    input("Press Enter to continue ")
    clear()

    play_main()
    quest_result = run_quest(player)

    if quest_result == "player_defeated":
        clear()
        print(f"{player.name} has been defeated during the journey!\n")
        show_title(
            "game-over_background.txt",
            overlay_file="game-over_text.txt",
            art_color=RETRO_BLUE,
            overlay_color=GOLD,
            delay=0.004,
        )
        return "defeat"

    if quest_result != "boss_reached":
        return quest_result

    wizard = EvilWizard("The Dark Wizard")
    clear()
    show_scene(
        "evil-castle_01.txt",
        text=(
            "YOU HAVE REACHED THE EVIL WIZARD'S CASTLE\n\n"
            "The final gate stands open. Your enemy is waiting."
        ),
        text_pos=(30, 12),
        text_color=RED,
        art_color=RED,
    )
    speak(CASTLE_ARRIVAL_NARRATIVE)
    input("Press Enter to enter the castle ")
    clear()
    show_scene(
        "profile_wizard.txt",
        text="THE EVIL WIZARD",
        text_pos=(30, 12),
        text_color=RED,
        art_color=RED,
    )
    stop_music()
    play_wizard_voice()
    return battle(player, wizard)


def main():
    """Run the game and always release optional multimedia services."""
    try:
        return _run_game()
    finally:
        shutdown_narration()
        shutdown_audio()
