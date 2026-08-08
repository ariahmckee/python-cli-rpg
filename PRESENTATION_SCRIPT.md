# Five-Minute Presentation Script

*Visual: Open on the title, then show two or three seconds each of quest and
battle artwork.*

Hi, I’m presenting **Defeat the Evil Wizard**, a terminal role-playing game
built for the Advanced Python module. The project has two major parts: the
turn-based battle that fulfills the assignment, and an extended quest and
presentation layer that leads into that battle.

*Visual: Show `game/characters.py`, highlighting `Character` and the four hero
classes. Then cut to the battle menu.*

The assignment focuses on object-oriented programming and turn-based game
logic. The base `Character` class manages shared state and behavior, including
health, maximum health, attack power, randomized attacks, healing, and stats.
Warrior, Mage, Archer, Paladin, and the Evil Wizard inherit from that base.

The four playable classes meet the character requirement, and each has two
class-specific abilities. The Warrior has Berzerk Blade and Golden Shield. The
Mage has Staff Quake and Teleport. The Archer has Quick Shot and Evade, and the
Paladin has Holy Strike and Divine Shield.

The battle menu supports normal attacks, limited special attacks, defensive
abilities, healing, stat display, and quitting. Healing cannot exceed maximum
health, and normal damage is randomized. After the player acts, the Wizard can
regenerate and retaliate. The loop continues until the player or Wizard is
defeated, producing the required victory or defeat outcome.

That complete assignment logic is isolated in `game/characters.py` and
`game/combat.py`. The artwork and audio make it more expressive, but they do not
replace the underlying battle rules.

*Visual: Show a quest scene and its three cardinal choices, then briefly show a
stage text file.*

The quest always advances through ten story stages, while a separate realm digit
selects one of ten environments arranged as a circular route.
Each choice moves to the previous, same, or next realm and appears as a left
turn, continuing forward, or a right turn from the player’s current heading.
Stage and realm digits pair each narrative with matching artwork, and the same
player state continues into the Wizard battle.

*Visual: Show an encounter image, the choice screen, and the result screen.*

Each stage also has a forty-five percent chance to trigger a special encounter
for its environment. Encounters are stored in one hundred external text files,
so narrative content is separate from Python control flow. Choices can heal the
player, cause damage, add an inventory item, or make no state change. Those
effects modify the same player object that later enters the Wizard battle.

The engine validates all expected stages, encounters, effect syntax, and image
references before play. Encounter artwork uses filename prefixes, so adding
another correctly named variant automatically adds it to that encounter’s
random image rotation.

*Visual: Show a source image beside the terminal. Run a prepared
`braille_art.py` command and reveal the generated Unicode output.*

The visual system is another major extension. The `braille_art.py` utility uses
Pillow to resize a source image and translate its pixels into Unicode Braille
dot patterns. Width, threshold, inversion, and dithering can be adjusted to get
the best terminal result.

The runtime renderer then loads those text files, applies true-color ANSI
styling, overlays images and text, and animates scenes line by line. Profile,
attack, defense, special-attack, and encounter prefixes also make artwork
rotations extensible without rewriting selection logic.

*Visual: Show the castle arrival and a short Wizard voice or music transition.*

The game also includes optional music and narration. Music changes across the
title, quest, battle, and victory sequences. Story and encounter narration use
text-to-speech, while the Wizard introduction layers several macOS voices for a
more dramatic effect. These systems initialize only when needed and fail
gracefully, so missing audio support does not prevent the game from running.

*Visual: Show the project tree, then finish on the victory or final title.*

Overall, the battle sequence directly satisfies the Advanced Python assignment:
inheritance, four playable classes, unique abilities, randomized damage,
bounded healing, interactive turns, Wizard behavior, and complete outcomes.
The quest engine, external content, Unicode artwork, validation, music, and
narration extend that foundation into a larger modular game. Thanks for
watching.
