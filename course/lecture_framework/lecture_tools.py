from __future__ import annotations

from fractions import Fraction

import numpy as np
from manim import *

from .matrix_components import (
    highlight,
    matrix,
    uniform_col_box,
    uniform_row_box,
)
from .visual_system import (
    ACCENT,
    COEFFICIENT,
    DELETE,
    WARM,
    WHITE,
    ar,
    math,
    math_parts,
    rtl_text_box,
)


def fit_width(mob, max_width=12.6):
    """Scale a mobject down only when it exceeds ``max_width``."""
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def rtl_mix(*pieces, y=1.35, buff=0.13, max_width=12.4):
    """Compose Arabic and mathematical pieces in visual left-to-right order."""
    group = VGroup(*pieces).arrange(RIGHT, buff=buff, aligned_edge=DOWN)
    fit_width(group, max_width)
    group.move_to([0, y, 0])
    return group


def calculation_panel(content, min_width=4.0, color=ACCENT, padding=(0.65, 0.42)):
    """Create the permanent Calculation box around existing content."""
    box = RoundedRectangle(
        width=max(min_width, content.width + padding[0]),
        height=content.height + padding[1],
        corner_radius=0.13,
        color=color,
        stroke_width=1.3,
    )
    box.set_fill(color, opacity=0.045).move_to(content)
    return box


def answer_panel(content, y=-0.20, color=ACCENT, min_width=3.6):
    """Create an answer box and place its content at the box centre."""
    box = RoundedRectangle(
        width=max(min_width, content.width + 0.58),
        height=max(0.90, content.height + 0.30),
        corner_radius=0.10,
        stroke_width=1.25,
        color=color,
    )
    box.set_stroke(opacity=0.46)
    box.set_fill(WHITE, opacity=0.015)
    box.move_to([0, y, 0])
    content.move_to(box.get_center())
    return VGroup(box, content)


def dimension_badge(tex, color=ACCENT, size=30):
    """Render a compact matrix-dimension badge such as 2 x 3."""
    badge = math(tex, size, color)
    box = RoundedRectangle(
        width=badge.width + 0.30,
        height=badge.height + 0.20,
        corner_radius=0.08,
        color=color,
        stroke_width=1.4,
    )
    box.set_fill(color, opacity=0.04)
    return VGroup(box, badge)


def matrix_with_label(label, values, x=0, y=-0.2, size=40, **kwargs):
    """Return an addressable matrix and a separate label to its left."""
    mob = matrix(values, x=x, y=y, size=size, **kwargs)
    label_mob = math(f"{label}=", size - 2, WHITE).next_to(mob, LEFT, buff=0.22)
    return mob, label_mob


def definition_paragraph(
    text,
    max_width=5.9,
    max_height=2.30,
    font_size=29,
    min_font_size=24,
    color=WHITE,
    line_spacing=0.16,
):
    """Create a fitted Arabic definition paragraph from one logical string."""
    return rtl_text_box(
        text,
        max_width=max_width,
        max_height=max_height,
        font_size=font_size,
        min_font_size=min_font_size,
        color=color,
        line_spacing=line_spacing,
    )


def _numeric_product(a, b):
    """Return an exact printable product for ordinary numeric matrix entries."""
    try:
        value = Fraction(str(a)) * Fraction(str(b))
    except (ValueError, ZeroDivisionError):
        return None
    if value.denominator == 1:
        return str(value.numerator)
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


class LectureToolsMixin:
    """Reusable lecture animations shared by the course scene classes."""

    def fit_width(self, mob, max_width=12.6):
        return fit_width(mob, max_width)

    def rtl_mix(self, *pieces, **kwargs):
        return rtl_mix(*pieces, **kwargs)

    def calculation_panel(self, content, **kwargs):
        return calculation_panel(content, **kwargs)

    def definition_paragraph(self, text, **kwargs):
        return definition_paragraph(text, **kwargs)

    def land_value(self, source, target, run_time=0.50):
        """Animate a copy into a hidden target without exposing it early."""
        flying = target.copy().set_opacity(1)
        self.play(TransformFromCopy(source, flying), run_time=run_time)
        target.set_opacity(1)
        self.remove(flying)
        return target

    def countdown(self, center=(0, -1.30, 0), values=(3, 2, 1, 0), wait_time=0.72):
        """Play the course countdown used before revealing an answer."""
        center = np.array(center, dtype=float)
        track = Circle(radius=0.58, color=ACCENT, stroke_width=2.3)
        track.set_stroke(opacity=0.72).move_to(center)
        number = math(str(values[0]), 44, WHITE).move_to(center)
        self.play(FadeIn(track), FadeIn(number), run_time=0.20)

        for value in values[1:]:
            self.wait(wait_time)
            new_number = math(str(value), 44, WHITE).move_to(center)
            self.play(ReplacementTransform(number, new_number), run_time=0.28)
            number = new_number

        self.play(FadeOut(number), FadeOut(track), run_time=0.22)

    def show_answer(self, content, **kwargs):
        """Create and reveal the permanent answer box."""
        group = answer_panel(content, **kwargs)
        self.play(FadeIn(group[0]), FadeIn(group[1]), run_time=0.40)
        return group

    def dimension_badge(self, tex, **kwargs):
        return dimension_badge(tex, **kwargs)

    def matrix_with_label(self, label, values, **kwargs):
        return matrix_with_label(label, values, **kwargs)

    def reveal_matrix_entries(self, source, target, run_time=0.30, order=None):
        """Reveal a result matrix entry-by-entry from a source or value label."""
        if order is None:
            order = [
                (i, j)
                for i in range(target.nrows)
                for j in range(target.ncols)
            ]
        for i, j in order:
            if hasattr(source, "cell"):
                origin = source.cell(i, j)
            else:
                origin = source
            self.land_value(origin, target.cell(i, j), run_time=run_time)
        return target

    def dimension_check(
        self,
        left,
        right,
        left_name="A",
        right_name="B",
        output_name="AB",
        y=-0.4,
    ):
        """Animate the matrix multiplication compatibility test."""
        valid = left[1] == right[0]
        da = math_parts(str(left[0]), r"\times", str(left[1]), font_size=48).move_to([-3.6, y, 0])
        db = math_parts(str(right[0]), r"\times", str(right[1]), font_size=48).move_to([0, y, 0])
        names = VGroup(
            math(left_name, 34).next_to(da, UP, buff=0.3),
            math(right_name, 34).next_to(db, UP, buff=0.3),
        )
        times = math(r"\times", 36).move_to([-1.8, y, 0])
        self.show(da, db, names, times)

        state_color = ACCENT if valid else DELETE
        guides = VGroup(highlight(da[2], state_color), highlight(db[0], state_color))
        inner = math_parts(
            str(left[1]), "=" if valid else r"\neq", str(right[0]),
            font_size=40, color=state_color,
        ).move_to([-1.8, y - 1.0, 0])
        self.play(
            Create(guides), TransformFromCopy(da[2], inner[0]),
            Write(inner[1]), TransformFromCopy(db[0], inner[2]), run_time=0.75,
        )
        self.wait(0.3)

        if valid:
            dc = math_parts(str(left[0]), r"\times", str(right[1]), font_size=48).move_to([3.6, y, 0])
            label = math(output_name, 34).next_to(dc, UP, buff=0.3)
            equals = math("=", 36).move_to([1.8, y, 0])
            self.play(
                FadeIn(equals), FadeIn(label), TransformFromCopy(da[0], dc[0]),
                Write(dc[1]), TransformFromCopy(db[2], dc[2]), run_time=0.8,
            )
            note = ar("نوع المصفوفة الناتجة", 25, COEFFICIENT).next_to(dc, DOWN, buff=0.45)
            self.show(note)
            output = VGroup(dc, label, equals, note)
        else:
            fail = ar("غير معرفة", 31, DELETE).move_to([3.6, y - 0.45, 0])
            product = math(output_name, 34).move_to([3.6, y + 0.4, 0])
            self.show(product, fail)
            output = VGroup(product, fail)

        return VGroup(da, db, names, times, guides, inner, output)

    def matrix_product_cell(
        self,
        A,
        B,
        C,
        i,
        j,
        guides=None,
        stage_prefix="PRODUCT",
        detailed=True,
        show_calculation_panel=False,
    ):
        """Teach one row-by-column product and land its value in ``C[i,j]``."""
        new_guides = VGroup(
            uniform_row_box(A, i, WARM),
            uniform_col_box(B, j, ACCENT),
            highlight(C.cell(i, j), COEFFICIENT, 0.07),
        )
        if guides is None:
            guides = new_guides
            self.play(Create(guides), run_time=0.4)
        else:
            self.play(Transform(guides, new_guides), run_time=0.55, rate_func=smooth)

        if not detailed:
            value = math(C.values[i][j], 33, COEFFICIENT).move_to([0, -2.6, 0])
            panel = calculation_panel(value) if show_calculation_panel else None
            if panel is not None:
                self.play(FadeIn(panel), run_time=0.15)
            self.play(FadeIn(value), run_time=0.15)
            self.land_value(value, C.cell(i, j), run_time=0.30)
            self.stop(f"{stage_prefix}_fast_cell_{i+1}{j+1}")
            self.play(FadeOut(value), run_time=0.15)
            if panel is not None:
                self.play(FadeOut(panel), run_time=0.15)
            return guides

        tokens = [rf"c_{{{i+1}{j+1}}}", "="]
        product_indices = []
        products = []
        for k in range(A.ncols):
            if k:
                tokens.append("+")
            product_indices.append(len(tokens))
            tokens.extend([f"({A.values[i][k]})", r"\cdot", f"({B.values[k][j]})"])
            products.append(_numeric_product(A.values[i][k], B.values[k][j]))

        equation = math_parts(*tokens, font_size=31).move_to([0, -2.45, 0])
        fit_width(equation, 12)
        panel = None
        if show_calculation_panel:
            panel = RoundedRectangle(
                width=max(7.3, equation.width + 0.65), height=1.32,
                corner_radius=0.13, color=ACCENT, stroke_width=1.3,
            )
            panel.set_fill(ACCENT, opacity=0.045).move_to([0, -2.77, 0])
            self.play(FadeIn(panel), run_time=0.18)

        self.show(equation[:2], time=0.25)
        for k, index in enumerate(product_indices):
            pair = VGroup(
                highlight(A.cell(i, k), COEFFICIENT, 0.05),
                highlight(B.cell(k, j), COEFFICIENT, 0.05),
            )
            if k:
                self.play(Write(equation[index - 1]), run_time=0.2)
            self.play(
                Create(pair),
                TransformFromCopy(A.cell(i, k), equation[index].set_color(WARM)),
                Write(equation[index + 1]),
                TransformFromCopy(B.cell(k, j), equation[index + 2].set_color(ACCENT)),
                run_time=0.6,
            )
            self.wait(0.20)
            self.play(FadeOut(pair), run_time=0.2)

        if all(value is not None for value in products):
            simplified_tokens = []
            for k, value in enumerate(products):
                if k:
                    simplified_tokens.append("+")
                simplified_tokens.append(value if not value.startswith("-") else f"({value})")
            simplified_tokens.extend(["=", C.values[i][j]])
        else:
            simplified_tokens = [C.values[i][j]]

        simplified = math_parts(*simplified_tokens, font_size=33).move_to([0, -3.18, 0])
        if len(simplified_tokens) > 1:
            self.play(TransformFromCopy(equation[2:], simplified[:-2]), run_time=0.55)
            self.play(Write(simplified[-2:]), run_time=0.4)
        else:
            self.play(FadeIn(simplified), run_time=0.3)
        self.land_value(simplified[-1], C.cell(i, j), run_time=0.65)
        self.stop(f"{stage_prefix}_cell_{i+1}{j+1}")
        self.play(FadeOut(equation), FadeOut(simplified), run_time=0.3)
        if panel is not None:
            self.play(FadeOut(panel), run_time=0.15)
        return guides
