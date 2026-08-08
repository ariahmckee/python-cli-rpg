# Quest Engine

The quest engine is the exploration layer that precedes the assignment's
turn-based Evil Wizard battle. It reads authored content directly from disk,
selects artwork and optional encounters, applies persistent effects to the
player, and returns control to the application when the boss is reached.

Keeping this document separate from the main README is useful because the quest
engine has its own content formats, filename conventions, validation rules, and
extension workflow. See [`README.md`](README.md) for installation, gameplay,
the battle assignment, and the complete application overview.

## Runtime flow

Each journey:

1. Selects a random starting environment and compass heading.
2. Visits ten progression stages in order.
3. Loads the stage content for the current progression index and environment.
4. Has a 45% chance to run a random encounter for that environment.
5. Presents three relative navigation choices: left, forward, and right.
6. Carries the selected heading and destination environment into the next stage.
7. Returns `boss_reached` after stage ten, or `player_defeated` if an encounter
   reduces the player's health to zero.

The displayed navigation labels use cardinal directions and destination hints:

```text
1. Head NORTH toward the seashore
2. Continue EAST toward the open meadow
3. Turn SOUTH into the enchanted forest
```

Option 2 always continues in the direction from which the player entered the
stage; options 1 and 3 turn left and right relative to that heading.

## Runtime content

The engine treats these checked-in directories as its source of truth:

```text
stages/       100 files named stage_{index:02d}_L{location}.txt
encounters/   100 files named EC{location}{encounter}.txt
images/       Unicode artwork used by stages and encounters
```

There are ten stage indices (`00` through `09`) and ten location digits (`0`
through `9`), producing one hundred possible stage files. Each location also
has ten encounter files, producing one hundred encounters.

Runtime imports never generate or overwrite quest content.

## Location map

| Digit | Environment |
| --- | --- |
| `0` | Meadow, plain, or clearing |
| `1` | Forest or enchanted forest |
| `2` | Stream, lake, or pond |
| `3` | Snowy mountains |
| `4` | Mine, cave, or cavernous path |
| `5` | River, lake, or waterfall |
| `6` | Dark forest |
| `7` | Desert, wasteland, or badlands |
| `8` | Arid mountains |
| `9` | Ocean or great lake |

These digits form a circular realm graph rather than ten unrelated choices:

```text
0 Meadow → 1 Forest → 2 Stream/Lake → 3 Snowy Mountains → 4 Mine
    → 5 River/Waterfall → 6 Dark Forest → 7 Wasteland
    → 8 Arid Mountains → 9 Ocean → 0 Meadow
```

From realm `L`, the three route destinations are normally `L - 1`, `L`, and
`L + 1`, with wraparound between `0` and `9`. The sequence makes neighboring
transitions broadly geographic—forest into water, snowy mountains into mines,
dark forest into wasteland, and arid mountains into ocean—while the ring avoids
dead ends and keeps all three options available in every realm.

## Stage format

A stage file contains a title, optional exact artwork filename, narrative, and
three choices. Choice destinations are location digits.

```text
TITLE: Stage 1 — Meadow
IMAGE: stage_L0_S0.txt
NARRATIVE:
Wind combs the meadow grass into long green waves.

CHOICES:
Go left along the path => 9
Follow the main trail => 0
Veer right toward the ridge => 1
```

The authored choice label is retained in parsed content. At runtime, the UI
combines the destination digit with the current heading to produce its cardinal
direction and destination description.

If `IMAGE:` is omitted, artwork selection follows this order:

1. Randomly choose a `.txt` file from `images/stages/L<location>/`, when that
   optional folder exists and contains artwork.
2. Otherwise use `stage_L<location>_S<index>.txt` from `images/`.

## Encounter format

An encounter contains a title, optional artwork prefix, narrative, two options,
and one effect for each option.

```text
TITLE: The Lake Leviathan
IMAGE: encounter_lake_leviathan.txt
NARRATIVE:
A vast scaled shape rolls beneath the lake.

OPTION1: Offer it provisions from your pack
OPTION1_EFFECT: ITEM:+leviathan_scale
OPTION2: Sprint past before it rises
OPTION2_EFFECT: DMG:-7
```

Supported effects are:

| Effect | Result |
| --- | --- |
| `HEAL:+5` | Restore health without exceeding `max_health` |
| `DMG:-7` | Reduce health without falling below zero |
| `ITEM:+name` | Append an item name to `player.inventory` |
| `NOCHANGE` | Leave player state unchanged |

Encounter choices and results each render on a cleared terminal screen.

## Encounter artwork rotation

An encounter `IMAGE:` field acts as a flat-file rotation prefix. For example:

```text
IMAGE: encounter_water_fisher.txt
```

automatically discovers:

```text
images/encounter_water_fisher.txt
images/encounter_water_fisher_02.txt
images/encounter_water_fisher_05.txt
```

Any additional `encounter_water_fisher_*.txt` file joins the rotation without a
Python code change. This convention also powers lake leviathans, ocean kraken,
dark-pact variants, and other encounter families.

Folder-managed variants are also supported. For an image prefix of
`encounter_forest_fae.txt`, artwork may be placed in:

```text
images/encounters/forest_fae/
```

Generic `encounter_sprite_*` artwork has a 35% chance to appear during eligible
meadow, forest, stream/lake, river, and mountain encounters. Sprites are chosen
only inside the encounter flow, never as normal stage artwork.

## Persistent player state

`run_quest(player)` expects an object with these attributes:

- `health`
- `max_health`
- `inventory`

The integrated game passes the selected `Character` instance. Damage, healing,
and collected items therefore persist into the Evil Wizard battle.

## Integration API

```python
from game.quest import run_quest

result = run_quest(player)

if result == "boss_reached":
    # Hand the same player to the battle sequence.
    ...
elif result == "player_defeated":
    ...
```

Possible outcomes are:

- `boss_reached`
- `player_defeated`
- `quest_aborted`

`quest_engine.py` is a compatibility wrapper and standalone demonstration
entry point for `game.quest`.

## Validation

The integrated game validates content before starting the journey. Validation
checks:

- All one hundred expected stage files exist.
- Every stage has a title, narrative, and exactly three valid choices.
- All one hundred expected encounter files exist.
- Every encounter has a title, narrative, two options, and valid effects.
- Explicit stage artwork exists.
- Every encounter artwork prefix resolves to at least one image.
- Required stage and sprite artwork is available.

Run validation directly:

```bash
python3 -c 'from game.quest import validate_quest_content; print(validate_quest_content())'
```

An empty list (`[]`) means validation passed.

Run the standalone demo:

```bash
python3 quest_engine.py
```

## Adding quest content

To modify an existing journey:

1. Edit the appropriate checked-in file under `stages/` or `encounters/`.
2. Add runtime Unicode artwork to `images/` using the documented prefix.
3. Keep stage choices mapped to valid location digits `0` through `9`.
4. Use only supported encounter-effect syntax.
5. Run content validation before playing.

Unused Unicode drafts belong in ignored `images/working/`. Raster source art
belongs in `assets/images/`; only the converted `.txt` artwork is loaded by the
quest engine.

## Terminal requirements

Use a UTF-8 terminal with ANSI true-color support. A maximized VS Code terminal
or dedicated terminal window with at least 200 columns is recommended. Narrow
terminals wrap Unicode rows and scramble the intended image layout.
