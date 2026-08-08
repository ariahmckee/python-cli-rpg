from pathlib import Path
import random
import shutil
import sys
import time
from typing import List, Tuple

from game.theme import RETRO_BLUE, WHITE

CSI = "\033["
RESET = CSI + "0m"
IMAGES_DIR = Path(__file__).resolve().parents[1] / "images"

def load_art(filename):
    path = IMAGES_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]


def choose_art(pattern):
    """Choose a random image filename matching an active artwork prefix."""
    candidates = sorted(IMAGES_DIR.glob(pattern))
    if not candidates:
        raise FileNotFoundError(f"No artwork matches {pattern!r}")
    return random.choice(candidates).name


def paint(lines, delay=0.01):
    for line in lines:
        print(line)
        time.sleep(delay)
        
        
def overlay_art(
    base_lines: List[str],
    top_lines: List[str],
    start_row: int = 0,
    start_col: int = 0,
    transparent_chars: str = " ⠀"
) -> List[str]:
    """
    Overlay one unicode art image on top of another.

    - base_lines: background image
    - top_lines: foreground image
    - start_row/start_col: where to place top image
    - transparent_chars:
        characters that should NOT overwrite base image
        default includes:
        normal space = " "
        braille blank = "⠀"
    """

    result = [list(line) for line in base_lines]

    for r, top_line in enumerate(top_lines):
        target_row = start_row + r

        if target_row >= len(result):
            break

        # extend row if needed
        if len(result[target_row]) < start_col + len(top_line):
            result[target_row].extend(
                [" "] * (start_col + len(top_line) - len(result[target_row]))
            )

        for c, ch in enumerate(top_line):
            target_col = start_col + c

            if ch not in transparent_chars:
                result[target_row][target_col] = ch

    return ["".join(row) for row in result]


def sgr(code: str) -> str:
    return CSI + code + "m"

def color_code(rgb: Tuple[int,int,int]) -> str:
    r,g,b = rgb
    return sgr(f"38;2;{r};{g};{b}")

def apply_colored_replacements(
    art_lines: List[str],
    replacements: List[Tuple[int, int, str, Tuple[int,int,int]]],
    art_color: Tuple[int,int,int] = (255,255,255),
    pad_char: str = " "
) -> List[str]:
    """
    - art_lines: list of original lines (top->bottom), no trailing newlines.
    - replacements: list of (line_idx, col, text, text_rgb).
      line_idx is 0-based index into art_lines.
    - art_color: RGB tuple for the base art.
    Returns list of lines (top->bottom) with ANSI color codes inserted.
    """
    art_pref = color_code(art_color)
    art_suf = RESET + art_pref

    # Make a modifiable copy and apply textual replacements (preserve character positions)
    lines = art_lines[:]
    for line_idx, col, text, _ in replacements:
        if not (0 <= line_idx < len(lines)):
            continue
        chars = list(lines[line_idx])
        text_chars = list(text)
        needed = col + len(text_chars)
        if needed > len(chars):
            chars.extend([pad_char] * (needed - len(chars)))
        chars[col:col + len(text_chars)] = text_chars
        lines[line_idx] = "".join(chars)

    # Organize replacements by line for color wrapping
    per_line_repls = {}
    for line_idx, col, text, text_rgb in replacements:
        if not (0 <= line_idx < len(lines)): continue
        per_line_repls.setdefault(line_idx, []).append((col, text, text_rgb))

    out_lines = []
    for i, line in enumerate(lines):
        if i not in per_line_repls:
            out_lines.append(art_pref + line + RESET)
            continue
        segs = []
        last = 0
        for col, text, text_rgb in sorted(per_line_repls[i], key=lambda x: x[0]):
            if col > last:
                segs.append((line[last:col], art_pref, None))
            text_prefix = color_code(text_rgb)
            segs.append((line[col:col+len(text)], text_prefix, art_suf))
            last = col + len(text)
        if last < len(line):
            segs.append((line[last:], art_pref, None))
        built = []
        for seg_text, pref, suf in segs:
            built.append(pref + seg_text + (suf or RESET))
        combined = "".join(built).replace(RESET + art_pref, art_pref)
        out_lines.append(combined + RESET)
    return out_lines

def print_top_down(lines: List[str], delay: float = 0.06):
    """
    Print lines top-to-bottom with a pause between each line.
    `lines` should be in display order (top -> bottom), already containing ANSI codes.
    """
    for line in lines:
        sys.stdout.write(line + "\n")
        sys.stdout.flush()
        time.sleep(delay)


def scroll_blank_screen(delay: float = 0.06, fraction: float = 1.0):
    """Scroll enough blank rows to move the previous frame off-screen."""
    terminal_rows = shutil.get_terminal_size(fallback=(100, 40)).lines
    blank_rows = max(1, round(terminal_rows * fraction))
    print_top_down([""] * blank_rows, delay=delay)


def prepare_scroll_from_bottom():
    """Place the cursor at the viewport bottom before a top-down credit roll."""
    terminal_rows = shutil.get_terminal_size(fallback=(100, 40)).lines
    sys.stdout.write("\n" * max(0, terminal_rows - 1))
    sys.stdout.flush()
  
        
def show_scene(
    base_file,
    text=None,
    text_pos=(0,0),
    text_color=WHITE,
    overlay_file=None,
    art_color=RETRO_BLUE,
    delay=0.01
):
    art = load_art(base_file)

    if overlay_file:
        overlay = load_art(overlay_file)
        art = overlay_art(art, overlay)

    replacements = []

    if text:
        # line, col = text_pos
        # replacements.append((line, col, text, text_color))
        start_line, col = text_pos
        for i, txt_line in enumerate(text.splitlines()):
            replacements.append((start_line + i, col, txt_line, text_color))

    rendered = apply_colored_replacements(
        art,
        replacements,
        art_color=art_color
    )

    print_top_down(rendered, delay=delay)
    
    
def show_title(
    base_file,
    text=None,
    text_pos=(0,0),
    text_color=WHITE,
    overlay_file=None,
    overlay_color=None,
    art_color=RETRO_BLUE,
    delay=0.01
):
    base = load_art(base_file)

    overlay_mask = set()
    final_art = [list(row) for row in base]

    if overlay_file:
        top = load_art(overlay_file)

        for r, line in enumerate(top):
            if r >= len(final_art):
                base_width = max((len(row) for row in final_art), default=0)
                final_art.append([" "] * max(base_width, len(line)))

            if len(final_art[r]) < len(line):
                final_art[r].extend([" "] * (len(line) - len(final_art[r])))

            for c, ch in enumerate(line):
                if ch not in (" ", "⠀"):
                    final_art[r][c] = ch
                    overlay_mask.add((r, c))

    # apply text replacement
    if text:
        row, col = text_pos
        for i, ch in enumerate(text):
            if row < len(final_art):
                if col + i >= len(final_art[row]):
                    final_art[row].extend(
                        [" "] * (col + i - len(final_art[row]) + 1)
                    )
                final_art[row][col+i] = ch
                overlay_mask.add((row, col+i))

    # render colors per character
    out_lines = []

    for r, row in enumerate(final_art):
        built = []

        for c, ch in enumerate(row):
            if (r, c) in overlay_mask:
                color = overlay_color or text_color
            else:
                color = art_color

            built.append(color_code(color) + ch)

        built.append(RESET)
        out_lines.append("".join(built))

    print_top_down(out_lines, delay=delay)
