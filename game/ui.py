"""Small terminal UI helpers shared by game flows."""


PANEL_WIDTH = 100
PANEL_DEPTH = 3


def clear():
    print("\033[2J\033[H", end="")


def print_panel(lines, *, width=PANEL_WIDTH, symbol="="):
    """Print prominent non-art UI without assuming a wide terminal."""
    if isinstance(lines, str):
        lines = lines.splitlines()
    border = symbol * width
    print("\n" * 4, end="")
    for _ in range(PANEL_DEPTH):
        print(border)
    print()
    for line in lines:
        print(line)
    print()
    for _ in range(PANEL_DEPTH):
        print(border)
