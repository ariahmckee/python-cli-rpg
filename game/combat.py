"""Turn-based boss combat and its ending sequences."""

import time

from game.audio import enter_battle, play_victory
from game.terminal_art import prepare_scroll_from_bottom, scroll_blank_screen, show_scene, show_title
from game.theme import DARK_GREY, GOLD, RED, RETRO_BLUE, RETRO_GREEN, WHITE
from game.ui import clear, print_panel

separator = "#####################################################"
credit_border = "#" * 100

image_credits = f"""{credit_border}

IMAGE CREDITS

Unicode artwork was converted with the project's Braille artwork engine.
Complete visual-source attribution is being researched and will be added.
This in-development project is for educational demonstration only.

{credit_border}"""

music_credits = f"""{credit_border}

MUSIC CREDITS

Title: Ambiente Minecraft — u_wf7ekyr6qb (Pixabay #455107)
Quest: Handpan Echoes in the Rain — ArizonaGuide (Pixabay #404605)
Battle: Game Minecraft Gaming Background Music
        — backgroundmusicforvideos (Pixabay #402451)
Victory: Victory - electronic video game soundtrack denouement credits
         — melodyayresgriffiths (Pixabay #153944)

Music used under the Pixabay Content License.
License certificates retained in music/ where available.
Complete visual-source attribution is still in development.
This project is currently presented for educational demonstration only.

{credit_border}"""

def battle(player, wizard):  
    
    enter_battle()
    
    while wizard.health > 0 and player.health > 0:
        clear()
        show_scene(
            "evil-castle_01.txt",
            text=(
                "YOUR TURN\n\n"
                "1. Attack\n"
                "2. Use Special Ability\n"
                "3. Use Defensive Ability\n"
                "4. Heal\n"
                "5. View Stats\n"
                "6. Quit"
            ),
            text_pos=(43, 12),
            text_color=WHITE,
            art_color=RED,
            delay=0.002,
        )

        choice = input("Choose an action: ")

        if choice == '1':
            clear()
            player.attack(wizard)
            input("Press Enter to continue ")
            clear()
        elif choice == '2':
            if player.special_attacks > 0:
                clear()
                player.special_attack(wizard)
                input("Press Enter to continue ")
                clear()
            else:
                print_panel([f"{player.name} doesn't have any special attacks left."])
                input("Press Enter to choose another action ")
                continue
        elif choice == '3':
            if player.defenses > 0:
                clear()
                player.defense()
                input("Press Enter to continue ")
                clear()
            else:
                print_panel([f"{player.name} doesn't have any special defenses left."])
                input("Press Enter to choose another action ")
                continue
        elif choice == '4':
            if player.healings <= 0:
                print_panel([f"{player.name} doesn't have any healings left."])
                input("Press Enter to choose another action ")
                continue
            elif player.health >= player.max_health:
                print_panel([f"{player.name} is already at full health."])
                input("Press Enter to choose another action ")
                continue
            else:
                clear()
                player.heal()
                input("Press Enter to continue ")
                clear()
        elif choice == '5':
            clear()
            print(f"\n\n\n\n\n{separator}{separator}\n")
            player.display_stats()
            wizard.display_stats()
            print(f"\n{separator}{separator}")
            
            input("\nPress Enter to continue ")
            continue
        elif choice == '6':
            clear()
            print("\n\n\n\n\n")
            show_title(
                "game-over_background.txt",
                overlay_file="game-over_text.txt",
                art_color=RETRO_BLUE,
                overlay_color=GOLD,
                delay=0.004
            )
            print("\n\n\n\n\n")
            return "quit"
        else:
            print_panel(["Invalid choice. Try again."])
            input("Press Enter to choose another action ")
            continue

        if wizard.health > 0:
            wizard.regenerate()
            input("Press Enter to continue ")
            clear()
            wizard.attack(player)
            input("Press Enter to continue ")
            clear()

        # Player defeated
        if player.health <= 0:
            clear()
            print(f"{player.name} has been defeated!\n")
            print("\n\n\n\n\n")
            show_title(
                "game-over_background.txt",
                overlay_file="game-over_text.txt",
                art_color=RETRO_BLUE,
                overlay_color=GOLD,
                delay=0.004
            )
            return "defeat"

    # Wizard defeated
    if wizard.health <= 0:
        clear()
        play_victory()
        prepare_scroll_from_bottom()
        show_title(
            "title_sigil.txt",
            overlay_file="credits_victory_text.txt",
            art_color=RED,
            overlay_color=GOLD,
            delay=0.2625
        )
        scroll_blank_screen(delay=0.2625)
        show_scene(
            "credits_images.txt",
            text=image_credits,
            text_pos=(30, 12),
            text_color=RETRO_GREEN,
            delay=0.2625
        )
        scroll_blank_screen(delay=0.2625, fraction=0.45)
        show_title(
            "credits_hat.txt",
            art_color=RETRO_BLUE,
            delay=0.2625,
        )
        scroll_blank_screen(delay=0.2625, fraction=0.5)
        show_scene(
            "credits_music.txt",
            text=music_credits,
            text_pos=(30, 12),
            text_color=RETRO_GREEN,
            delay=0.2625
        )
        scroll_blank_screen(delay=0.2625)
        show_title(
            "title_sigil.txt",
            art_color=RED,
            delay=0.2625
        )
        time.sleep(2.5)
        show_title(
            "title_sigil.txt",
            overlay_file="title_text.txt",
            art_color=RED,
            overlay_color=DARK_GREY,
            delay=0
        )
        input("Press Enter to exit ")
        clear()
        return "victory"
