#!/usr/bin/env python3

import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import svgwrite

SVG_SIZE = 20, 20
BORDER_SIZE = 0.8


def create_svg(text, output_path, font_path="arial-bold.ttf", *, background="white", recenter=False):

    FONT_SIZE = 13 if len(text) <= 2 else 10

    radius = SVG_SIZE[0] / 2
    center = (SVG_SIZE[0] / 2, SVG_SIZE[1] / 2)
    cx, cy = center

    font = TTFont(font_path)
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = FONT_SIZE / font["head"].unitsPerEm

    dwg = svgwrite.Drawing(output_path, size=SVG_SIZE)

    # Draw Background
    dwg.add(dwg.circle(center=center, r=radius, fill="black"))
    dwg.add(dwg.circle(center=center, r=radius - BORDER_SIZE, fill=background))

    glyphs_to_render = []
    total_ink_width = 0

    for char in text:
        glyph_name = cmap.get(ord(char), ".notdef")
        glyph = glyph_set[glyph_name]

        # Use BoundsPen to find the exact "ink" coordinates
        bp = BoundsPen(glyph_set)
        glyph.draw(bp)

        if bp.bounds:
            x_min, y_min, x_max, y_max = bp.bounds
            tight_width = x_max - x_min
        else:
            # Fallback for invisible characters (like space)
            x_min = 0
            tight_width = font["hmtx"][glyph_name][0] * 0.5

        glyphs_to_render.append({
            'glyph': glyph,
            'x_min': x_min,
            'tight_width': tight_width
        })
        total_ink_width += tight_width

    # Calculate total layout width
    LETTER_SPACING = 90
    if text in ["10", "11", "12", "13", "14", "15", "16"]:
        LETTER_SPACING = 300

    spacing_total = (len(text) - 1) * LETTER_SPACING
    total_width_scaled = (total_ink_width + spacing_total) * scale

    # Horizontal center
    current_x = cx - total_width_scaled / 2

    # Edge-case recentering, reused from predvestnik_N.py
    if recenter:
        if text == "1":
            current_x -= 0.7
        if text == "7":
            current_x += 0.3
        if text == "11":
            current_x -= 0.5

    # Vertical center: Using 0.38 * ascent is a good baseline for most fonts
    ascent = font["hhea"].ascent * scale
    y_baseline = cy + (ascent * 0.38)

    group = dwg.g(fill="black")

    for item in glyphs_to_render:
        pen = SVGPathPen(glyph_set)

        # KEY: We subtract x_min to eliminate the "side bearing" (empty space)
        # This makes the "1" behave like a narrow character rather than a wide one.
        transform = TransformPen(pen, (
            scale, 0,
            0, -scale,
            current_x - (item['x_min'] * scale),
            y_baseline
        ))

        item['glyph'].draw(transform)
        group.add(dwg.path(d=pen.getCommands()))

        # Advance current_x by only the ink width + the small spacing
        current_x += (item['tight_width'] + LETTER_SPACING) * scale

    dwg.add(group)
    dwg.save()


YELLOW = "rgb(96.078431%, 85.882353%, 0%)"
WHITE = "white"

# --- Execution ---
if __name__ == "__main__":
    os.makedirs("out/rychlostnik/3", exist_ok=True)
    for i in range(10, 161, 5):
        create_svg(str(i), f"out/rychlostnik/3/{{{i}}}.svg", background=WHITE)
    create_svg("?", "out/rychlostnik/3/unknown.svg", background=WHITE)

    os.makedirs("out/predvestnik/3", exist_ok=True)
    for i in range(10, 161, 10):
        create_svg(str(i // 10), f"out/predvestnik/3/{{{i}}}.svg", background=YELLOW, recenter=True)
    create_svg("?", "out/predvestnik/3/unknown.svg", background=YELLOW, recenter=True)
