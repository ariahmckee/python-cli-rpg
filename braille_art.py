#!/usr/bin/env python3
# braille_art.py — convert image to Unicode Braille art (prints to stdout)
# Requires: pillow
# pip install pillow
# run: python3 braille_art.py <filename> --width <pix width>

import sys
import argparse
from PIL import Image

# Braille dot numbering:
# (col,row) -> bit index (1-based in Unicode spec)
# dots:
# 1 4
# 2 5
# 3 6
# 7 8
DOT_MAP = [
    (0,0,0x1),  # dot1
    (0,1,0x2),  # dot2
    (0,2,0x4),  # dot3
    (1,0,0x8),  # dot4
    (1,1,0x10), # dot5
    (1,2,0x20), # dot6
    (0,3,0x40), # dot7
    (1,3,0x80), # dot8
]

def image_to_braille(img, target_width, invert=False, threshold=None, dither=False):
    # Each braille char represents a block 2x4 pixels. Compute needed size in pixels.
    w_px = target_width * 2
    h_px = int(round(img.height * (w_px / img.width) * (1/2)))  # keep aspect ratio: width doubled, height quarters
    img = img.convert('L')  # grayscale
    if dither:
        img = img.resize((w_px, h_px), resample=Image.NEAREST).convert('1')  # simple threshold dither
    else:
        img = img.resize((w_px, h_px), resample=Image.LANCZOS)
    pixels = img.load()

    lines = []
    for y in range(0, h_px, 2):
        line_chars = []
        for x in range(0, w_px, 2):
            mask = 0
            for (dx,dy,bit) in DOT_MAP:
                px = x + dx
                py = y + dy
                if px < w_px and py < h_px:
                    lum = pixels[px, py]
                    if dither:
                        on = (lum == 0)  # '1' mode: 0 = black
                    else:
                        if threshold is None:
                            on = lum < 128
                        else:
                            on = lum < threshold
                    if invert:
                        on = not on
                    if on:
                        mask |= bit
            ch = chr(0x2800 + mask)
            line_chars.append(ch)
        lines.append(''.join(line_chars))
    return '\n'.join(lines)

def main(argv):
    p = argparse.ArgumentParser(description='Convert image to Unicode braille art.')
    p.add_argument('input', help='input image file (jpg, png, etc.)')
    p.add_argument('--width', '-w', type=int, default=80, help='output braille character columns (default: 80)')
    p.add_argument('--invert', action='store_true', help='invert light/dark mapping')
    p.add_argument('--threshold', type=int, help='grayscale threshold 0-255 (default: automatic 128)')
    p.add_argument('--dither', action='store_true', help='use simple dither (monochrome) for higher contrast')
    args = p.parse_args(argv)

    try:
        img = Image.open(args.input)
    except Exception as e:
        sys.exit(f'Error opening image: {e}')

    art = image_to_braille(img, args.width, invert=args.invert, threshold=args.threshold, dither=args.dither)
    print(art)

if __name__ == '__main__':
    main(sys.argv[1:])
