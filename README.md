# Defeat the Evil Wizard

Defeat the Evil Wizard is a terminal-based Python role-playing game built for
the Coding Temple Advanced Python module. The player selects a hero, travels
through a randomized ten-stage quest, resolves optional encounters, and enters
a turn-based boss battle against the Evil Wizard.

The project began with the module's battle assignment and expands it with a
file-backed quest engine, Unicode Braille artwork, music, narration, animated
terminal presentation, encounter effects, relative cardinal navigation, and a
scrolling credit sequence.

## Assignment requirements

The battle system is the assignment-complete core of the project. It satisfies
the Advanced Python module requirements independently of the added quest and
presentation layers:

- `Character` provides shared state and behavior through object-oriented
  inheritance.
- `Warrior`, `Mage`, `Archer`, and `Paladin` provide all four required playable
  classes.
- Every hero has an offensive special ability and a defensive ability:
  - Warrior: Berzerk Blade and Golden Shield
  - Mage: Staff Quake and Teleport
  - Archer: Quick Shot and Evade
  - Paladin: Holy Strike and Divine Shield
- Normal attacks use randomized damage.
- Healing restores health without exceeding the character's maximum health.
- The interactive turn menu supports normal attacks, special attacks,
  defensive abilities, healing, stat display, and quitting.
- The Evil Wizard regenerates health and retaliates after player turns.
- The battle ends with explicit victory or defeat behavior.

The assignment entry point remains [`defeat-the-evil-wizard.py`](defeat-the-evil-wizard.py),
while the implementation is separated into focused modules under `game/`.

## Battle and quest architecture

The project deliberately keeps the required battle logic separate from the
larger adventure:

| Component | Responsibility |
| --- | --- |
| `game/characters.py` | OOP character models, health, attacks, healing, and class abilities |
| `game/combat.py` | Assignment battle loop, boss turns, outcomes, and ending sequence |
| `game/quest.py` | Ten-stage journey, encounters, navigation, effects, and content validation |
| `game/app.py` | Connects title, character selection, quest, castle arrival, and battle |
| `game/terminal_art.py` | Loads, colors, overlays, and animates Unicode artwork |
| `game/audio.py` | Optional title, quest, battle, and victory music |
| `game/narration.py` | Optional narration and text-to-speech fallback behavior |
| `game/wizard_voice.py` | Layered Evil Wizard voice configuration |

The quest returns `boss_reached` only after the journey is complete. `game/app.py`
then creates the Evil Wizard and hands the existing player object—with its
current health and inventory—to the standalone battle sequence.

Detailed quest content and extension documentation lives in
[`README_quest_engine.md`](README_quest_engine.md).

## How the journey map works

The quest tracks two coordinates independently. The stage index always advances
from `00` through `09`, controlling story progress and proximity to the Wizard.
The realm digit can move to the previous, same, or next environment at each
stage, creating a branching route without allowing arbitrary geographic jumps.

| Digit | Realm type |
| ---: | --- |
| `0` | Meadow, plain, or clearing |
| `1` | Forest or enchanted forest |
| `2` | Stream, lake, or pond |
| `3` | Snowy mountains |
| `4` | Mine, cave, or cavern |
| `5` | River, lake, or waterfall |
| `6` | Dark forest |
| `7` | Desert, wasteland, or badlands |
| `8` | Arid mountains |
| `9` | Ocean or great lake |

The realms form a ring: Meadow leads toward Forest, then water, Snowy mountains,
mines, rivers, Dark forest, desert, Arid mountains, and ocean before wrapping
back to Meadow. This ordering provides plausible neighboring transitions while
allowing every playthrough to take a different route.

Stage narratives use `stage_{index}_L{realm}.txt`; their default images reverse
the coordinates as `stage_L{realm}_S{index}.txt`. For example,
`stage_03_L2.txt` is the fourth-stage water narrative and pairs with
`stage_L2_S3.txt`. Encounters use `EC{realm}{encounter}.txt`, so `EC27.txt` is
water-realm encounter seven.

## Added features

- Ten-stage, file-backed quest with ten environment types
- One hundred stage files and one hundred optional encounter files
- Relative cardinal navigation: turn left, continue forward, or turn right
- Random starting environment and compass heading
- Healing, damage, inventory, and no-change encounter effects
- Prefix-driven artwork rotation for encounters and character actions
- Per-class profile, attack, special-attack, and defense artwork
- Unicode Braille scene rendering with ANSI true-color overlays
- Image-to-Braille conversion utility powered by Pillow
- Optional looping music with scene transitions
- Optional spoken narration and a layered macOS Wizard voice
- Animated victory sequence and scrolling credits
- Quest-content and artwork validation before play
- Graceful multimedia fallback when optional packages or devices are unavailable

## Requirements

- Python 3.9 or newer
- A UTF-8 terminal with ANSI true-color support
- A terminal width of at least 200 columns for the intended artwork layout

Optional packages enable multimedia and artwork conversion:

```bash
python3 -m pip install pygame pyttsx3 pillow
```

- `pygame` enables music.
- `pyttsx3` enables cross-platform narration.
- `Pillow` is required only by `braille_art.py` when converting new images.
- On macOS, the layered Wizard voice can also use the built-in `say` command.

The game remains playable if optional audio or narration initialization fails.

## Running the game

From the project root:

```bash
python3 defeat-the-evil-wizard.py
```

For the intended presentation, maximize the VS Code terminal or use a dedicated
terminal window. Narrow terminals wrap Unicode rows and make the artwork appear
scrambled.

To disable optional multimedia:

```bash
WIZARD_MUSIC=0 WIZARD_NARRATION=0 python3 defeat-the-evil-wizard.py
```

Narration can use a preferred installed voice:

```bash
WIZARD_VOICE=Tessa python3 defeat-the-evil-wizard.py
```

## Playing

1. Start the game and select Warrior, Mage, Archer, or Paladin.
2. Enter a character name.
3. Travel through ten quest stages using the three relative cardinal choices.
4. Resolve optional encounters; their effects carry into the boss battle.
5. Defeat the Evil Wizard using attacks, limited special abilities, defensive
   abilities, and healing.

## Artwork workflow

Runtime Unicode artwork lives in `images/`. Raster source material lives in
`assets/images/`, while ignored drafts live in `images/working/`.

Convert a JPG or PNG to Braille art with:

```bash
python3 braille_art.py "path/to/source.png" --width 140 --dither --invert
```

Save the result directly into the runtime artwork directory:

```bash
python3 braille_art.py "path/to/source.png" --width 140 --dither --invert \
  > images/example_01.txt
```

Character and encounter rotations use documented filename prefixes, allowing
new variants to be added without rewriting selection logic.

## Project structure

```text
defeat-the-evil-wizard.py   Main game entry point
game/                       Application, battle, quest, UI, and multimedia code
stages/                     Runtime quest-stage content
encounters/                 Runtime encounter content
images/                     Runtime Unicode artwork
assets/images/              Raster source artwork
music/                      Four runtime music tracks and relevant licenses
braille_art.py              Image-to-Unicode conversion tool
quest_engine.py             Standalone quest-engine compatibility entry point
README_quest_engine.md      Quest authoring and integration documentation
```

## Validation

Run the standalone quest demo:

```bash
python3 quest_engine.py
```

Validate all stage files, encounter files, and referenced artwork without
starting the game:

```bash
python3 -c 'from game.quest import validate_quest_content; print(validate_quest_content())'
```

An empty list (`[]`) means the checked-in quest content passed validation.

## Credits

Artwork and music attribution is presented in the in-game credit sequence. Relevant music license files are retained beside the active tracks in `music/`.
