#!/usr/bin/env python3

import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import svgwrite


RED_COLOR = "rgb(85.098039%, 15.686275%, 23.137255%)"


def create_svg(text, output_path, direction, font_path="arial-bold.ttf"):
    WIDTH, HEIGHT = 14.0, round(14.0 * 500 / 450, 2)  # 14 x 15.56 (450:500)
    BORDER = 0.8
    SHOULDER_Y = 8.85  # ~57% down from top for upward arrow
    FONT_SIZE = 6.2

    font = TTFont(font_path)
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = FONT_SIZE / font["head"].unitsPerEm

    dwg = svgwrite.Drawing(output_path, size=(WIDTH, HEIGHT), viewBox=f"0 0 {WIDTH} {HEIGHT}")

    # Black rectangle background
    dwg.add(dwg.rect(
        insert=(0, 0),
        size=(WIDTH, HEIGHT),
        fill="black",
    ))

    # Position the number near the shoulder line (matching the real Czech sklonovnik)
    base_center_y = 8.45

    if direction == "up":
        points = [
            (BORDER, HEIGHT - BORDER),
            (WIDTH - BORDER, HEIGHT - BORDER),
            (WIDTH - BORDER, SHOULDER_Y),
            (WIDTH / 2, BORDER),
            (BORDER, SHOULDER_Y),
        ]
        center_y = base_center_y
    elif direction == "down":
        points = [
            (BORDER, BORDER),
            (WIDTH - BORDER, BORDER),
            (WIDTH - BORDER, HEIGHT - SHOULDER_Y),
            (WIDTH / 2, HEIGHT - BORDER),
            (BORDER, HEIGHT - SHOULDER_Y),
        ]
        center_y = HEIGHT - base_center_y
    else:
        raise ValueError(f"Unknown direction: {direction}")

    dwg.add(dwg.polygon(points=points, fill="white"))

    glyphs_to_render = []
    total_ink_width = 0
    digit_y_min = None
    digit_y_max = None

    for char in text:
        glyph_name = cmap.get(ord(char), ".notdef")
        glyph = glyph_set[glyph_name]

        bp = BoundsPen(glyph_set)
        glyph.draw(bp)

        if bp.bounds:
            x_min, y_min, x_max, y_max = bp.bounds
            tight_width = x_max - x_min
            if char != ",":
                digit_y_min = y_min if digit_y_min is None else min(digit_y_min, y_min)
                digit_y_max = y_max if digit_y_max is None else max(digit_y_max, y_max)
        else:
            x_min = 0
            tight_width = font["hmtx"][glyph_name][0] * 0.5

        glyphs_to_render.append({
            "glyph": glyph,
            "x_min": x_min,
            "tight_width": tight_width,
        })
        total_ink_width += tight_width

    LETTER_SPACING = 90
    if text in ("10", "15"):
        LETTER_SPACING = 300
    elif "," in text:
        LETTER_SPACING = 70

    spacing_total = (len(text) - 1) * LETTER_SPACING
    total_width_scaled = (total_ink_width + spacing_total) * scale

    current_x = (WIDTH - total_width_scaled) / 2

    # Exact vertical centering based on digit ink bounds
    ink_mid_y = ((digit_y_min + digit_y_max) / 2) * scale
    y_baseline = center_y + ink_mid_y

    group = dwg.g(fill=RED_COLOR)

    for item in glyphs_to_render:
        pen = SVGPathPen(glyph_set)
        transform = TransformPen(pen, (
            scale, 0,
            0, -scale,
            current_x - (item["x_min"] * scale),
            y_baseline,
        ))
        item["glyph"].draw(transform)
        group.add(dwg.path(d=pen.getCommands()))
        current_x += (item["tight_width"] + LETTER_SPACING) * scale

    dwg.add(group)
    dwg.save()


def create_rovina_svg(output_path):
    WIDTH, HEIGHT = 14.0, round(14.0 * 500 / 450, 2)  # 14 x 15.56 (450:500)
    BORDER = 0.8
    SHOULDER_Y = 8.85
    SPLIT_Y = HEIGHT - SHOULDER_Y  # 6.71, where the downward arrow begins

    dwg = svgwrite.Drawing(output_path, size=(WIDTH, HEIGHT), viewBox=f"0 0 {WIDTH} {HEIGHT}")
    dwg.add(dwg.rect(insert=(0, 0), size=(WIDTH, HEIGHT), fill="black"))
    dwg.add(dwg.rect(
        insert=(BORDER, BORDER),
        size=(WIDTH - 2 * BORDER, SPLIT_Y - BORDER),
        fill="white",
    ))
    dwg.save()


if __name__ == "__main__":
    values = [("2,5", "{2.5}")] + [(str(v), f"{{{v}}}") for v in range(5, 61, 5)] + [("?", "unknown")]
    for subdir, direction in [("stoupani_trate", "up"), ("klesani_trate", "down")]:
        out_dir = f"out/sklonovnik/{subdir}"
        os.makedirs(out_dir, exist_ok=True)
        for label, fname in values:
            create_svg(label, f"{out_dir}/{fname}.svg", direction)

    os.makedirs("out/sklonovnik", exist_ok=True)
    create_rovina_svg("out/sklonovnik/rovina.svg")
