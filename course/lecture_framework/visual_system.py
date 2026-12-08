from __future__ import annotations

from html import escape
import os
from pathlib import Path
import re

import manimpango
from fontTools.ttLib import TTFont
from manim import *

# ============================================================
# PERMANENT COURSE VISUAL SYSTEM
# ============================================================
BG = "#0B0D10"
ACCENT = "#58C4DD"
MUTED = "#9FA6B2"
WARM = "#F4A261"
COEFFICIENT = "#FFD166"
VARIABLE = "#7BD88F"
DELETE = "#FF6B6B"

config.background_color = BG
config.frame_width = 128 / 9
config.frame_height = 8

WEIGHT_REGULAR = "NORMAL"
WEIGHT_BOLD = "BOLD"

# IMPORTANT:
# Keep your existing /assets folder beside the lecture project.
# Font files are intentionally NOT bundled in this framework package.
FONT_DIR = Path(__file__).resolve().parent.parent / "assets"
FONT_FILES = {
    "Regular": FONT_DIR / "thmanyahserifdisplay-Regular.otf",
    "Bold": FONT_DIR / "thmanyahserifdisplay-Bold.otf",
}


def register_course_fonts():
    families = []

    for label, font_path in FONT_FILES.items():
        if not font_path.is_file():
            raise FileNotFoundError(
                f"{label} font file was not found:\n{font_path}\n\n"
                "Expected the existing course assets folder beside the project."
            )

        with TTFont(str(font_path)) as font:
            family = font["name"].getDebugName(16) or font["name"].getDebugName(1)

        if not family:
            raise RuntimeError(
                f"Could not read the font family from:\n{font_path}"
            )

        manimpango.register_font(str(font_path.resolve()))
        families.append(family)

    if len(set(families)) != 1:
        raise RuntimeError(
            "The Regular and Bold font files must belong to the same family. "
            f"Detected families: {families}"
        )

    family = families[0]

    if family not in set(manimpango.list_fonts()):
        raise RuntimeError(
            f"Font family {family!r} was registered but is not visible to Pango."
        )

    return family


TEXT_FONT = (register_course_fonts() if all(path.is_file() for path in FONT_FILES.values())
             else os.environ.get("GS203_FONT", "DejaVu Sans"))
AR_FONT = TEXT_FONT


def ar(text_ar, size=28, color=WHITE, weight=WEIGHT_REGULAR):
    """
    Stable Arabic path used in Lecture 1-1:
    one complete logical RTL string through MarkupText/Pango.

    Do NOT embed Arabic inside MathTex.
    """
    return MarkupText(
        escape(text_ar),
        font=AR_FONT,
        font_size=size,
        color=color,
        weight=weight,
        disable_ligatures=False,
    )


def en(text_en, size=28, color=WHITE, weight=WEIGHT_REGULAR):
    return Text(
        str(text_en),
        font=TEXT_FONT,
        font_size=size,
        color=color,
        weight=weight,
        disable_ligatures=False,
    )


# Text-style stacked fractions: only numerator/denominator become smaller.
# Preserve source strings and numerical matrix values; normalize rendering only.
def compact_fraction_tex(tex):
    return re.sub(r"\\(?:dfrac|frac)(?![A-Za-z])",lambda _:r"\tfrac",str(tex))


def math_parts(*tex,font_size=44,color=WHITE,compact_fractions=True,**kwargs):
    rendered=[compact_fraction_tex(t) if compact_fractions else str(t) for t in tex]
    mob=MathTex(*rendered,font_size=font_size,color=color,**kwargs)
    mob.source_tex_strings=tuple(str(t) for t in tex)
    return mob


def math(tex,size=44,color=WHITE,*,compact_fractions=True):
    return math_parts(tex,font_size=size,color=color,compact_fractions=compact_fractions)


def at(mob, x=0, y=0):
    return mob.move_to([x, y, 0])


def place_back_to_back(ar_mob, en_mob, y, gap=0.30):
    """
    Arabic on the LEFT, English on the RIGHT.
    Their inner edges remain close to the center seam.
    """
    ar_mob.move_to([
        -gap / 2 - ar_mob.width / 2,
        y,
        0,
    ])

    en_mob.move_to([
        gap / 2 + en_mob.width / 2,
        y,
        0,
    ])


def start_from_center(mob, side, y):
    x = -0.06 if side == "ar" else 0.06
    mob.move_to([x, y, 0])
    mob.set_opacity(0)


def rtl_text_box(
    text,
    max_width=4.65,
    max_height=2.30,
    font_size=29,
    min_font_size=22,
    color=WHITE,
    line_spacing=0.16,
):
    """
    Stable automatic Arabic paragraph renderer.

    The source is one normal Arabic string.
    Wrapping is calculated word-by-word, but every displayed line is
    rendered as one complete MarkupText object.
    """
    words = text.strip().split()
    current_size = font_size
    paragraph = None

    while current_size >= min_font_size:
        wrapped_lines = []
        current_line = ""

        for word in words:
            candidate = word if not current_line else f"{current_line} {word}"
            probe = ar(
                candidate,
                current_size,
                color,
                WEIGHT_REGULAR,
            )

            if probe.width <= max_width:
                current_line = candidate
            else:
                if current_line:
                    wrapped_lines.append(current_line)
                current_line = word

        if current_line:
            wrapped_lines.append(current_line)

        paragraph = VGroup(
            *[
                ar(
                    line,
                    current_size,
                    color,
                    WEIGHT_REGULAR,
                )
                for line in wrapped_lines
            ]
        ).arrange(
            DOWN,
            aligned_edge=RIGHT,
            buff=line_spacing,
        )

        if paragraph.height <= max_height:
            return paragraph

        current_size -= 1

    return paragraph
