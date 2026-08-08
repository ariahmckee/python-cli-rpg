# Five-Minute Presentation Outline

## Presentation goal

Demonstrate that the turn-based battle satisfies the Advanced Python assignment,
then show how the project extends that core with a quest engine, encounter
system, Unicode artwork, music, and narration.

Keep the presentation moving by showing short, prepared clips instead of
playing an entire randomized game live.

## Before recording

- Maximize the terminal and allow at least 200 columns.
- Increase the terminal font size only enough to remain readable without
  wrapping the artwork.
- Confirm music and narration are enabled.
- Prepare one short clip or deterministic run for each demo moment:
  - character selection and a normal battle turn;
  - a quest stage with cardinal choices;
  - an encounter choice and resulting effect;
  - an image being converted with `braille_art.py`;
  - castle arrival, Wizard voice, or music transition.
- Keep `game/characters.py`, `game/combat.py`, and `game/quest.py` open in editor
  tabs for quick code references.

## Timed outline

### 0:00–0:20 — Introduction

**On screen:** Title slide, then a brief montage of quest art and battle art.

- Introduce *Defeat the Evil Wizard* as an Advanced Python terminal RPG.
- State the structure: assignment-complete battle core plus an extended quest
  and presentation layer.

### 0:20–1:35 — Assignment requirements and battle core

**On screen:** `game/characters.py`, followed by a short battle-menu clip.

Quick requirement checklist:

- OOP inheritance through `Character` and four playable subclasses.
- Warrior, Mage, Archer, and Paladin.
- Two class-specific abilities per hero.
- Randomized normal-attack damage.
- Healing capped at maximum health.
- Interactive turn-based action menu and stat display.
- Evil Wizard regeneration and retaliation.
- Victory and defeat outcomes.

Briefly explain:

- `game/characters.py` owns character state and abilities.
- `game/combat.py` owns the assignment battle loop.
- Limited special attacks, defenses, and healing add resource decisions.
- Artwork changes by class and action without changing the battle rules.

### 1:35–2:35 — Quest-stage logic

**On screen:** A quest scene, then `game/quest.py` and one file under `stages/`.

High-level mechanics—keep the spoken explanation to these three lines:

- The stage number always advances from `00` to `09`, while a separate realm
  digit selects one of ten environments arranged as a circular route.
- Each choice moves to the previous, same, or next realm and is displayed as a
  left turn, continuing forward, or a right turn from the current heading.
- Filenames combine stage and realm digits to pair each narrative with its
  matching image; the same player state then continues into battle.

### 2:35–3:20 — Encounter system

**On screen:** Encounter art, two choices, then the result on a fresh screen.

- Every stage has a 45% chance to trigger one of ten encounters for its current
  environment.
- One hundred encounter files keep story content outside the Python logic.
- Supported effects: healing, damage, inventory items, or no change.
- Validation checks all stage files, encounters, effects, and artwork before the
  journey starts.
- Prefix-based image discovery automatically rotates matching encounter art.

### 3:20–4:00 — Unicode artwork engine

**On screen:** Source image, conversion command, generated `.txt`, then the
result rendered in color.

- `braille_art.py` uses Pillow to resize and convert images to grayscale or
  dithered pixels.
- Each Unicode Braille character represents a small dot matrix.
- The renderer supports width, inversion, threshold, and dithering controls.
- `game/terminal_art.py` adds RGB color, overlays, text placement, and animated
  top-down rendering.
- Naming prefixes allow new action and encounter variants to join rotations.

### 4:00–4:35 — Music and voice

**On screen:** `game/audio.py`, castle arrival, and a short Wizard reveal clip.

- Music changes between title, quest, battle, and victory sequences.
- Narration reads story and encounter content.
- The Wizard reveal uses layered macOS voices, with cross-platform narration as
  a fallback.
- Multimedia initializes lazily and fails gracefully, so the game remains
  playable without it.

### 4:35–5:00 — Architecture and closing

**On screen:** Project tree, then victory/title footage.

- Emphasize modular separation: characters, combat, quest, artwork, audio, and
  narration.
- Content is file-backed and validated rather than embedded in one large script.
- Reaffirm that the battle meets the assignment requirements while the quest
  and multimedia systems demonstrate further Python design and integration.
- Close with a brief victory or title shot.

## If time runs short

Keep these sections in order of priority:

1. Assignment battle checklist
2. Quest and encounter architecture
3. Unicode art conversion
4. Music and narration
5. Prefix-based rotations and detailed project organization
