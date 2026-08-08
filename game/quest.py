"""File-backed branching quest engine."""

import random
from pathlib import Path

from game.narration import speak
from game.terminal_art import show_scene
from game.theme import RETRO_GREEN
from game.ui import clear, print_panel

# Date: 2026-04-21
# Usage:
#   python quest_engine.py              # run standalone demo
#   from quest_engine import run_quest, validate_quest_content
#   run_quest(player)                   # integrate with your game; returns a quest outcome

# ---------------------------
# CONFIG / FILENAMES PATTERN
# ---------------------------
# Stage filename pattern: stage_{index:02d}_L{loc}.txt  where index ranges 00..09 (10 stages)
# Example: stage_03_L2.txt  -> 4th stage (index 3) with location type 2
# Encounter filename pattern: EC{loc}{enc}.txt  where loc and enc are single digits (00..99)
# Example: EC28.txt -> location type 2, encounter 8
# Folders created: ./stages , ./encounters , ./images
# ---------------------------

NUM_STAGES = 10
PROJECT_DIR = Path(__file__).resolve().parents[1]
STAGES_DIR = PROJECT_DIR / "stages"
ENCOUNTERS_DIR = PROJECT_DIR / "encounters"
IMAGES_DIR = PROJECT_DIR / "images"

LOCATION_TYPES = {
    0: "Meadow / Plain / Clearing",
    1: "Forest / Enchanted Forest",
    2: "Stream / Lake / Pond",
    3: "Mountains / Snowy Mountains",
    4: "Mine / Cave / Cavernous Pathway",
    5: "River / Lake / Waterfall",
    6: "Dark Forest",
    7: "Desert / Wastelands / Badlands",
    8: "Mountains (arid)",
    9: "Ocean / Great Lake",
}

DESTINATION_DESCRIPTIONS = {
    0: "toward the open meadow",
    1: "into the enchanted forest",
    2: "toward the lakeshore",
    3: "toward the snowy mountain pass",
    4: "into the cavernous mine",
    5: "toward the river and waterfall",
    6: "into the dark forest",
    7: "across the wasteland",
    8: "toward the arid peaks",
    9: "toward the seashore",
}

SPRITE_IMAGES = tuple(
    path.name for path in sorted(IMAGES_DIR.glob("encounter_sprite_*.txt"))
)

# Sprites can wander into every woodland, grassland, waterway, or mountain
# environment. Keeping this as a chance rather than adding eight entries to
# every pool prevents them from overwhelming the location-specific artwork.
SPRITE_LOCATIONS = {0, 1, 2, 3, 5, 6, 8}


def stage_image(index, location, requested_image):
    """Return authored art, folder-managed art, or the legacy stage image."""
    if requested_image:
        return requested_image
    folder = IMAGES_DIR / "stages" / f"L{location}"
    variants = sorted(folder.glob("*.txt")) if folder.is_dir() else []
    if variants:
        return str(random.choice(variants).relative_to(IMAGES_DIR))
    return f"stage_L{location}_S{index}.txt"


def encounter_image_variants(requested_image):
    """Return art matching an ``encounter_<type>`` base name or folder."""
    variants = []
    if requested_image:
        requested_path = IMAGES_DIR / requested_image
        if requested_path.is_file():
            variants.append(requested_image)

        stem = Path(requested_image).stem
        if stem.startswith("encounter_"):
            variants.extend(
                path.name for path in sorted(IMAGES_DIR.glob(f"{stem}_*.txt"))
            )

        key = stem.removeprefix("encounter_")
        folder = IMAGES_DIR / "encounters" / key
        if folder.is_dir():
            variants.extend(
                str(path.relative_to(IMAGES_DIR)) for path in sorted(folder.glob("*.txt"))
            )
    return tuple(dict.fromkeys(variants))


def encounter_image(requested_image, location=None):
    """Choose matching encounter art, with ambient sprites when appropriate."""
    variants = encounter_image_variants(requested_image)
    if location in SPRITE_LOCATIONS and random.random() < 0.35:
        return random.choice(SPRITE_IMAGES)
    return random.choice(variants) if variants else requested_image or "encounter_blank.txt"


DIRECTIONS = ("North", "East", "South", "West")


def cardinal_options(heading, options):
    """Map authored destinations to left, forward, and right headings."""
    heading_index = DIRECTIONS.index(heading)
    headings = (
        DIRECTIONS[(heading_index - 1) % 4],
        DIRECTIONS[heading_index],
        DIRECTIONS[(heading_index + 1) % 4],
    )
    return [
        (direction, destination, authored_label)
        for direction, (authored_label, destination) in zip(headings, options)
    ]

# ---------------------------
# TXT FILE FORMAT (simple, parseable)
# Each file is plain text with sections indicated by UPPERCASE tags at start of line:
# TITLE: one-line title
# IMAGE: optional image filename (from images folder)
# NARRATIVE: one or more lines (blank line ends narrative)
# CHOICES: lines of the form "label => next_loc_digit"  (for stages only)
# ENCOUNTER: for encounter files only, structured:
#   OPTION1: description
#   OPTION1_EFFECT: HEAL:+5 or DMG:-10 or ITEM:+potion or NOCHANGE
#   OPTION2: description
#   OPTION2_EFFECT: ...
# NOTES: parser ignores other lines but these fields are required where applicable
# ---------------------------

# ---------------------------
# QUEST CONTENT
# ---------------------------
# The checked-in files under stages/ and encounters/ are the single source of
# truth. Runtime imports do not generate or rewrite quest content.

# ---------------------------
# Parser & Run logic (keeps main logic minimal)
# ---------------------------
def read_stage_file_text(text):
    # parse minimal fields: TITLE, IMAGE (optional), NARRATIVE, CHOICES
    lines = text.splitlines()
    i = 0
    title = ""
    image = None
    narrative_lines = []
    choices = []
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("TITLE:"):
            title = line.split("TITLE:")[1].strip()
            i += 1
            continue
        if line.startswith("IMAGE:"):
            image = line.split("IMAGE:")[1].strip()
            i += 1
            continue
        if line.startswith("NARRATIVE:"):
            i += 1
            while i < len(lines) and lines[i].strip() != "":
                narrative_lines.append(lines[i])
                i += 1
            i += 1
            continue
        if line.startswith("CHOICES:"):
            i += 1
            while i < len(lines) and lines[i].strip() != "":
                choices.append(lines[i].strip())
                i += 1
            # CHOICES may not have blank line after; collect until end
            while i < len(lines):
                if lines[i].strip():
                    choices.append(lines[i].strip())
                i += 1
            break
        i += 1
    return {"title": title, "image": image, "narrative": "\n".join(narrative_lines), "choices": choices}

def read_encounter_file_text(text):
    lines = text.splitlines()
    title = ""
    image = None
    narrative_lines = []
    opt1 = opt1_eff = opt2 = opt2_eff = ""
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("TITLE:"):
            title = line.split("TITLE:")[1].strip()
            i += 1; continue
        if line.startswith("IMAGE:"):
            image = line.split("IMAGE:")[1].strip()
            i += 1; continue
        if line.startswith("NARRATIVE:"):
            i += 1
            while i < len(lines) and lines[i].strip() != "":
                narrative_lines.append(lines[i])
                i += 1
            i += 1
            continue
        if line.startswith("OPTION1:"):
            opt1 = line.split("OPTION1:")[1].strip()
            if not opt1 and i + 1 < len(lines):
                i += 1
                opt1 = lines[i].strip()
            i += 1; continue
        if line.startswith("OPTION1_EFFECT:"):
            opt1_eff = line.split("OPTION1_EFFECT:")[1].strip()
            if not opt1_eff and i + 1 < len(lines):
                i += 1
                opt1_eff = lines[i].strip()
            i += 1; continue
        if line.startswith("OPTION2:"):
            opt2 = line.split("OPTION2:")[1].strip()
            if not opt2 and i + 1 < len(lines):
                i += 1
                opt2 = lines[i].strip()
            i += 1; continue
        if line.startswith("OPTION2_EFFECT:"):
            opt2_eff = line.split("OPTION2_EFFECT:")[1].strip()
            if not opt2_eff and i + 1 < len(lines):
                i += 1
                opt2_eff = lines[i].strip()
            i += 1; continue
        i += 1
    return {"title": title, "image": image, "narrative": "\n".join(narrative_lines),
            "option1": opt1, "option1_effect": opt1_eff,
            "option2": opt2, "option2_effect": opt2_eff}

def load_stage_text(index, loc_digit):
    """Load one checked-in stage file from the project content directory."""
    path = STAGES_DIR / f"stage_{index:02d}_L{loc_digit}.txt"
    return path.read_text(encoding="utf-8")

def load_encounter_text(loc_digit, enc_digit):
    """Load one checked-in encounter file from the project content directory."""
    path = ENCOUNTERS_DIR / f"EC{loc_digit}{enc_digit}.txt"
    return path.read_text(encoding="utf-8")

def _valid_effect(effect):
    if effect == "NOCHANGE":
        return True
    if effect.startswith("ITEM:+"):
        return bool(effect[len("ITEM:+"):].strip())
    if effect.startswith("HEAL:+"):
        value = effect[len("HEAL:+"):]
        return value.isdigit()
    if effect.startswith("DMG:-"):
        value = effect[len("DMG:-"):]
        return value.isdigit()
    return False

def validate_quest_content():
    """Return validation errors for all checked-in stages and encounters."""
    errors = []

    configured_images = {
        f"stage_L{location}_S{index}.txt"
        for location in LOCATION_TYPES
        for index in range(NUM_STAGES)
    }
    configured_images.update(SPRITE_IMAGES)
    for image in sorted(configured_images):
        if not (IMAGES_DIR / image).is_file():
            errors.append(f"Missing configured image: {image}")

    for index in range(NUM_STAGES):
        for loc in LOCATION_TYPES:
            path = STAGES_DIR / f"stage_{index:02d}_L{loc}.txt"
            if not path.is_file():
                errors.append(f"Missing stage file: {path.name}")
                continue

            stage = read_stage_file_text(path.read_text(encoding="utf-8"))
            if not stage["title"]:
                errors.append(f"{path.name}: missing TITLE")
            if not stage["narrative"]:
                errors.append(f"{path.name}: missing NARRATIVE")
            if len(stage["choices"]) != 3:
                errors.append(f"{path.name}: expected 3 choices")

            for choice in stage["choices"]:
                try:
                    label, destination = choice.rsplit("=>", 1)
                    destination = int(destination.strip())
                    if not label.strip() or destination not in LOCATION_TYPES:
                        raise ValueError
                except ValueError:
                    errors.append(f"{path.name}: invalid choice {choice!r}")

            if stage["image"] and not (IMAGES_DIR / stage["image"]).is_file():
                errors.append(f"{path.name}: missing image {stage['image']}")

    for loc in LOCATION_TYPES:
        for encounter_number in range(10):
            path = ENCOUNTERS_DIR / f"EC{loc}{encounter_number}.txt"
            if not path.is_file():
                errors.append(f"Missing encounter file: {path.name}")
                continue

            encounter = read_encounter_file_text(path.read_text(encoding="utf-8"))
            for field in ("title", "narrative", "option1", "option2"):
                if not encounter[field]:
                    errors.append(f"{path.name}: missing {field.upper()}")
            for field in ("option1_effect", "option2_effect"):
                if not _valid_effect(encounter[field]):
                    errors.append(f"{path.name}: invalid {field.upper()} {encounter[field]!r}")

            if encounter["image"] and not encounter_image_variants(encounter["image"]):
                errors.append(f"{path.name}: missing image {encounter['image']}")

    return errors

# Effect application helper
def apply_effect(player, effect_str):
    # effect_str examples: HEAL:+5  DMG:-3  ITEM:+potion  NOCHANGE
    if not effect_str or effect_str.strip().upper() == "NOCHANGE":
        return "Nothing changes."
    eff = effect_str.strip()
    if eff.startswith("HEAL:") or eff.startswith("+"):
        v = int(eff.split(":")[-1].replace("+",""))
        player.health = min(player.max_health, player.health + v)
        return f"Recovered {v} health. Health: {player.health}/{player.max_health}."
    if eff.startswith("DMG:") or eff.startswith("-"):
        v = int(eff.split(":")[-1].replace("+",""))
        # DMG:-7 gives '-7'
        if isinstance(v, int):
            # ensure subtract
            player.health = max(0, player.health + v)  # v is negative
            return f"Lost {abs(v)} health. Health: {player.health}/{player.max_health}."
    if eff.startswith("ITEM:"):
        itm = eff.split("ITEM:", 1)[1].strip().lstrip("+")
        # simplistic item handling: add to inventory list
        player.inventory.append(itm)
        return f"Added {itm} to inventory."
    # fallback: try parse +/- numbers
    if eff.startswith("+") or eff.startswith("-"):
        v = int(eff)
        player.health = max(0, min(player.max_health, player.health + v))
        return f"Health changed by {v}. Health: {player.health}/{player.max_health}."
    return "The encounter has no recognized effect."

# ---------------------------
# Main quest function
# ---------------------------
def run_quest(player):
    """
    Run the journey using the same Character object that will enter battle.

    Returns "boss_reached", "player_defeated", or "quest_aborted".
    """
    content_errors = validate_quest_content()
    if content_errors:
        print("Quest content validation failed:")
        for error in content_errors:
            print(f"- {error}")
        return "quest_aborted"

    # Every journey visits all ten progression stages; only its environment and
    # encounters are randomized.
    loc = random.randrange(10)
    heading = random.choice(DIRECTIONS)
    current_index = 0
    # Display initial info
    while True:
        clear()
        text = load_stage_text(current_index, loc)
        parsed = read_stage_file_text(text)
        show_scene(
            stage_image(current_index, loc, parsed['image']),
            text=f"{parsed['title']}\n\n{parsed['narrative']}",
            text_pos=(8, 12),
            text_color=RETRO_GREEN
        )
        speak(parsed['narrative'])
        input("\nPress Enter to continue...")
        # Random chance of special encounter (e.g., 45% chance)
        if random.random() < 0.45:
            # choose random encounter digit 0-9 and load the encounter for current loc
            enc_digit = random.randrange(10)
            clear()
            etxt = load_encounter_text(loc, enc_digit)
            if etxt:
                ep = read_encounter_file_text(etxt)
                show_scene(
                    encounter_image(ep['image'], loc),
                    text=f"{ep['title']}\n\n{ep['narrative']}",
                    text_pos=(8, 12),
                    text_color=RETRO_GREEN
                )
                speak(ep['narrative'])
                clear()
                print_panel(["SPECIAL ENCOUNTER", "", "1) " + ep['option1'], "2) " + ep['option2']])
                choice = ""
                while choice not in ("1","2"):
                    choice = input("Choose 1 or 2: ").strip()
                if choice == "1":
                    result = apply_effect(player, ep['option1_effect'])
                    clear()
                    print_panel([f"Result: {result}"])
                else:
                    result = apply_effect(player, ep['option2_effect'])
                    clear()
                    print_panel([f"Result: {result}"])
                input("\nPress Enter to continue...")
                if player.health <= 0:
                    return "player_defeated"
        # After encounter (or none), show choices for next location digit
        parsed = read_stage_file_text(text)
        print()
        # parse choices lines of form "label => digit"
        options = []
        for c in parsed['choices']:
            if "=>" in c:
                label, digit = c.split("=>")
                options.append((label.strip(), int(digit.strip())))
            else:
                # ignore malformed
                pass
        if not options:
            print("No choices found; ending quest.")
            return "quest_aborted"
        # If current_index is last stage, we've reached the tower
        if current_index == NUM_STAGES - 1:
            return "boss_reached"
        # present choices
        clear()
        directional_options = cardinal_options(heading, options)
        panel_lines = [f"Stage {current_index+1} — choose your path:", ""]
        verbs = ("Head", "Continue", "Turn")
        panel_lines.extend(
            f"{i}. {verb} {direction.upper()} {DESTINATION_DESCRIPTIONS[destination]}"
            for i, (verb, (direction, destination, _))
            in enumerate(zip(verbs, directional_options), start=1)
        )
        print_panel(panel_lines)
        choice = ""
        valid = [str(i) for i in range(1, len(options)+1)]
        while choice not in valid:
            choice = input(f"Choose {', '.join(valid)}: ").strip()
        heading, chosen_digit, _ = directional_options[int(choice)-1]
        # advance stage index by +1, set loc to chosen_digit
        current_index += 1
        loc = chosen_digit
        # loop continues
    

def main_demo():
    print("Quest Engine demo. This uses the checked-in quest content.")
    errors = validate_quest_content()
    if errors:
        print("Quest content validation failed:")
        for error in errors:
            print(f"- {error}")
        return

    # Minimal object matching the Character state used by the integrated game.
    from types import SimpleNamespace
    player = SimpleNamespace(health=20, max_health=40, inventory=[])
    print("\nStarting quest demo with a sample player (health 20/40).")
    input("Press Enter to begin quest...")
    result = run_quest(player)
    print(f"\nQuest ended: {result}")

if __name__ == "__main__":
    main_demo()
