"""
Lecture 1-2 — Matrix Operations
Built on the tested Lecture Framework v1.1.

Scientific source:
    Lecture 1-2 Word sheet supplied by the instructor.

Design rules inherited from Lecture 1-1:
- Arabic prose/definitions use MarkupText/Pango through ar().
- Mathematical expressions use MathTex through math().
- No Arabic is embedded inside MathTex.
- Matrix entries remain individually addressable through EntryMatrix.
- Row/column highlighting uses the permanent framework geometry.
- Exercises leave board space for live solution.
- No Manim Slides behavior is added yet.

Run from the same folder that contains the working lecture_framework package:

    manim -pql lecture_1_2.py MatrixOperationsLecture

Final render:

    manim -pqh --fps 60 lecture_1_2.py MatrixOperationsLecture
"""

from __future__ import annotations

from logical_applications import matrix_equation_application, product_equation_application
import numpy as np
from lecture_framework import (
    ACCENT,
    BG,
    COEFFICIENT,
    DELETE,
    MUTED,
    VARIABLE,
    WARM,
    WEIGHT_BOLD,
    WEIGHT_REGULAR,
    CourseLecture,
    EntryMatrix,
    ar,
    at,
    bracket_pair,
    en,
    highlight,
    math,
    matrix,
    place_back_to_back,
    start_from_center,
    uniform_col_box,
    uniform_row_box,
)

from manim import *


class MatrixOperationsLecture(CourseLecture):
    COURSE_CODE = "MATH III – GS203"
    COURSE_AR = "رياضة 3"
    CHAPTER_AR = "الباب الأول — المصفوفات وجبر المصفوفات"
    LECTURE_AR = "المحاضرة \u200e1-2\u200e — العمليات على المصفوفات"
    LECTURE_EN = "Lecture 1-2"
    INSTRUCTOR_AR = "م. محمد كميل"

    # ============================================================
    # CONSTRUCTION ORDER
    # ============================================================
    def construct(self):
        self.next_section("B Formal intro")
        self.formal_intro()

        self.next_section("C Scalar multiplication")
        self.scalar_multiplication()

        self.next_section("D Example 1")
        self.example_one()

        self.next_section("E Addition subtraction")
        self.addition_subtraction()

        self.next_section("F Example 2")
        self.example_two()

        self.next_section("G Addition properties")
        self.addition_properties()

        self.next_section("H Zero and additive inverse")
        self.zero_and_additive_inverse()
        self.next_section("Application 1 — matrix equation")
        self.matrix_equation_application()

        self.next_section("I Matrix multiplication")
        self.matrix_multiplication()

        self.next_section("J Example 3")
        self.example_three()
        self.next_section("Application 2 — product equation")
        self.product_equation_application()

        self.next_section("K Multiplication properties")
        self.multiplication_properties()

        self.next_section("L Identity and zero")
        self.identity_and_zero()

        self.next_section("M Matrix powers")
        self.matrix_powers()

        self.next_section("N Example 4")
        self.example_four()

        self.next_section("O Power identities")
        self.power_identities()

        self.next_section("P Exercises")
        self.exercises()

        self.next_section("Q Theory")
        self.theoretical_test()

        self.next_section("R Homework")
        self.homework_section()

    # ============================================================
    # SMALL LECTURE-SPECIFIC HELPERS
    # ============================================================
    def _land_value(self, source, target, run_time=0.50):
        # Animate an independent copy: a hidden cell in an already visible
        # matrix must not become visible before the travelling value arrives.
        flying = target.copy().set_opacity(1)
        self.play(TransformFromCopy(source, flying), run_time=run_time)
        target.set_opacity(1)
        self.remove(flying)

    def _fit_width(self, mob, max_width=12.6):
        if mob.width > max_width:
            mob.scale_to_fit_width(max_width)
        return mob

    def _rtl_mix(self, *pieces, y=1.35, buff=0.13, max_width=12.4):
        """
        `pieces` are supplied in VISUAL left-to-right order.
        The Arabic semantic beginning should therefore usually be last.
        """
        group = VGroup(*pieces).arrange(
            RIGHT,
            buff=buff,
            aligned_edge=DOWN,
        )
        self._fit_width(group, max_width)
        group.move_to([0, y, 0])
        return group

    def _countdown(self, center=(0, -1.30, 0)):
        center = np.array(center, dtype=float)

        track = Circle(
            radius=0.58,
            color=ACCENT,
            stroke_width=2.3,
        )
        track.set_stroke(opacity=0.72)
        track.move_to(center)

        number = math("3", 44, WHITE).move_to(center)

        self.play(
            FadeIn(track),
            FadeIn(number),
            run_time=0.20,
        )

        for value in ["2", "1", "0"]:
            self.wait(0.72)
            new_number = math(value, 44, WHITE).move_to(center)
            self.play(
                ReplacementTransform(number, new_number),
                run_time=0.28,
            )
            number = new_number

        self.play(
            FadeOut(number),
            FadeOut(track),
            run_time=0.22,
        )

    def _answer_box(self, content, y=-0.20, color=ACCENT, min_width=3.6):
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

        self.play(
            FadeIn(box),
            FadeIn(content),
            run_time=0.40,
        )
        return VGroup(box, content)

    def _dimension_badge(self, tex, color=ACCENT, size=30):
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

    def _matrix_with_label(self, label, values, x, y, size=40, **kwargs):
        M = matrix(
            values,
            x=x,
            y=y,
            size=size,
            **kwargs,
        )
        lab = math(f"{label}=", size - 2, WHITE).next_to(
            M,
            LEFT,
            buff=0.22,
        )
        return M, lab

    def _calculation_panel(self, content, min_width=4.0):
        box = RoundedRectangle(
            width=max(min_width, content.width + 0.65),
            height=content.height + 0.42,
            corner_radius=0.13,
            color=ACCENT,
            stroke_width=1.3,
        )
        box.set_fill(ACCENT, opacity=0.045).move_to(content)
        return box

    def _product_cell_demo(
        self,
        A,
        B,
        C,
        i,
        j,
        equation_tex=None,
        guides=None,
        stage_prefix="M04",
        detailed=True,
        calculation_panel=False,
    ):
        new = VGroup(
            uniform_row_box(A, i, WARM),
            uniform_col_box(B, j, ACCENT),
            highlight(C.cell(i, j), COEFFICIENT, 0.07),
        )
        if guides is None:
            guides = new
            self.play(Create(guides), run_time=0.4)
        else:
            self.play(Transform(guides, new), run_time=0.55, rate_func=smooth)
        if not detailed:
            result = math(C.values[i][j], 33, COEFFICIENT).move_to([0, -2.6, 0])
            panel = self._calculation_panel(result) if calculation_panel else None
            if panel is not None:
                self.play(FadeIn(panel), run_time=0.15)
            self.play(FadeIn(result), run_time=0.15)
            self._land_value(result, C.cell(i, j), run_time=0.30)
            self.stop(f"{stage_prefix}_fast_cell_{i+1}{j+1}")
            self.play(FadeOut(result), run_time=0.15)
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
            tokens.extend(
                ["(" + A.values[i][k] + ")", r"\cdot", "(" + B.values[k][j] + ")"]
            )
            products.append(int(A.values[i][k]) * int(B.values[k][j]))
        equation = MathTex(*tokens, font_size=31).move_to([0, -2.45, 0])
        self._fit_width(equation, 12)
        panel = None
        if calculation_panel:
            panel = RoundedRectangle(
                width=max(7.3, equation.width + 0.65),
                height=1.32,
                corner_radius=0.13,
                color=ACCENT,
                stroke_width=1.3,
            )
            panel.set_fill(ACCENT, opacity=0.045).move_to([0, -2.77, 0])
            self.play(FadeIn(panel), run_time=0.18)
        self.show(equation[:2], time=0.25)
        for k, idx in enumerate(product_indices):
            pair = VGroup(
                highlight(A.cell(i, k), COEFFICIENT, 0.05),
                highlight(B.cell(k, j), COEFFICIENT, 0.05),
            )
            if k:
                self.play(Write(equation[idx - 1]), run_time=0.2)
            self.play(
                Create(pair),
                TransformFromCopy(A.cell(i, k), equation[idx].set_color(WARM)),
                Write(equation[idx + 1]),
                TransformFromCopy(B.cell(k, j), equation[idx + 2].set_color(ACCENT)),
                run_time=0.6,
            )
            self.wait(0.20)
            self.play(FadeOut(pair), run_time=0.2)
        sum_tokens = []
        for k, value in enumerate(products):
            if k:
                sum_tokens.append("+")
            sum_tokens.append(str(value) if value >= 0 else f"({value})")
        sum_tokens.extend(["=", C.values[i][j]])
        simplified = MathTex(*sum_tokens, font_size=33).move_to([0, -3.18, 0])
        self.play(TransformFromCopy(equation[2:], simplified[:-2]), run_time=0.55)
        self.play(Write(simplified[-2:]), run_time=0.4)
        self._land_value(simplified[-1], C.cell(i, j), run_time=0.65)
        self.stop(f"{stage_prefix}_cell_{i+1}{j+1}")
        self.play(FadeOut(equation), FadeOut(simplified), run_time=0.3)
        if panel is not None:
            self.play(FadeOut(panel), run_time=0.15)
        return guides

    def prelude(self):
        title = ar(
            "كيف نجمع نتائج امتحانين؟",
            35,
            WHITE,
            WEIGHT_BOLD,
        ).move_to([0, 2.70, 0])

        subtitle = ar(
            "ثلاثة طلاب — مادتان — امتحان نصفي ونهائي",
            24,
            MUTED,
            WEIGHT_REGULAR,
        ).move_to([0, 2.18, 0])

        self.show(title, subtitle)
        self.stop("P01_context")

        midterm = matrix(
            [[32, 38], [28, 37], [40, 35]],
            x=-3.05,
            y=0.05,
            size=35,
            h_buff=0.85,
            v_buff=0.42,
        )
        final = matrix(
            [[53, 52], [50, 45], [52, 53]],
            x=3.05,
            y=0.05,
            size=35,
            h_buff=0.85,
            v_buff=0.42,
        )

        mid_title = en(
            "Midterm 40%",
            25,
            ACCENT,
            WEIGHT_BOLD,
        ).next_to(midterm, UP, buff=0.32)

        final_title = en(
            "Final 60%",
            25,
            WARM,
            WEIGHT_BOLD,
        ).next_to(final, UP, buff=0.32)

        mid_cols = VGroup(
            en("Math", 19, MUTED),
            en("Physics", 19, MUTED),
        )
        for j in range(2):
            mid_cols[j].move_to(
                [
                    midterm.col(j).get_center()[0],
                    midterm.brackets.get_top()[1] + 0.35,
                    0,
                ]
            )

        final_cols = VGroup(
            en("Math", 19, MUTED),
            en("Physics", 19, MUTED),
        )
        for j in range(2):
            final_cols[j].move_to(
                [
                    final.col(j).get_center()[0],
                    final.brackets.get_top()[1] + 0.35,
                    0,
                ]
            )

        # Keep the exam titles on a separate line above subject headings.
        mid_title.next_to(mid_cols, UP, buff=0.22)
        final_title.next_to(final_cols, UP, buff=0.22)

        student_names_mid = VGroup()
        student_names_final = VGroup()
        for i, name in enumerate(["Ahmed", "Mohamed", "Ali"]):
            left_name = en(name, 20, MUTED)
            left_name.next_to(midterm.row(i), LEFT, buff=0.42)
            student_names_mid.add(left_name)

            right_name = en(name, 20, MUTED)
            right_name.next_to(final.row(i), LEFT, buff=0.42)
            student_names_final.add(right_name)

        self.play(
            FadeIn(midterm),
            FadeIn(final),
            FadeIn(mid_title),
            FadeIn(final_title),
            FadeIn(mid_cols),
            FadeIn(final_cols),
            FadeIn(student_names_mid),
            FadeIn(student_names_final),
            run_time=0.75,
        )
        self.stop("P02_two_exams")

        # Remove semantic labels and focus on the numerical structures.
        self.play(
            FadeOut(student_names_mid),
            FadeOut(student_names_final),
            FadeOut(mid_cols),
            FadeOut(final_cols),
            FadeOut(subtitle),
            run_time=0.35,
        )

        plus = math("+", 58, WHITE).move_to([0, 0.05, 0])

        result_matrix = matrix(
            [[85, 90], [78, 82], [92, 88]],
            x=0,
            y=-1.72,
            size=35,
            h_buff=0.85,
            v_buff=0.42,
        )
        result_matrix.entries.set_opacity(0)
        result_label = ar(
            "المجموع الكلي",
            25,
            WHITE,
            WEIGHT_BOLD,
        ).next_to(result_matrix, LEFT, buff=0.40)

        self.play(
            FadeIn(plus),
            FadeIn(result_matrix),
            FadeIn(result_label),
            run_time=0.55,
        )

        pairs = [
            (0, 0, r"32+53=85"),
            (0, 1, r"38+52=90"),
            (1, 0, r"28+50=78"),
            (1, 1, r"37+45=82"),
            (2, 0, r"40+52=92"),
            (2, 1, r"35+53=88"),
        ]

        for i, j, tex in pairs:
            b1 = SurroundingRectangle(
                midterm.cell(i, j),
                color=ACCENT,
                stroke_width=2,
                buff=0.06,
            )
            b2 = SurroundingRectangle(
                final.cell(i, j),
                color=WARM,
                stroke_width=2,
                buff=0.06,
            )
            b3 = SurroundingRectangle(
                result_matrix.cell(i, j),
                color=COEFFICIENT,
                stroke_width=2,
                buff=0.06,
            )
            eq = math(tex, 29, WHITE).move_to([0, -3.00, 0])

            self.play(
                Create(b1),
                Create(b2),
                Create(b3),
                FadeIn(eq),
                run_time=0.30,
            )
            self.play(
                Indicate(midterm.cell(i, j), color=ACCENT, scale_factor=1.08),
                Indicate(final.cell(i, j), color=WARM, scale_factor=1.08),
                run_time=0.32,
            )
            self._land_value(eq, result_matrix.cell(i, j), run_time=0.48)
            self.play(
                FadeOut(b1),
                FadeOut(b2),
                FadeOut(b3),
                FadeOut(eq),
                run_time=0.22,
            )

        self.stop("P03_matrix_addition_motivation")

        bridge_ar = ar(
            "هذه واحدة من العمليات الأساسية على المصفوفات",
            28,
            WHITE,
            WEIGHT_BOLD,
        ).move_to([0, -3.10, 0])

        self.play(FadeIn(bridge_ar), run_time=0.40)
        self.stop("P04_bridge")
        self.wait(0.6)

    # ============================================================
    # B — FORMAL INTRO + persistent header
    # ============================================================
    def formal_intro(self):
        self.clean()

        chapter_ar = ar(
            self.CHAPTER_AR,
            24,
            MUTED,
            WEIGHT_REGULAR,
        )

        lecture_ar = ar(
            "المحاضرة \u200e1-2\u200e",
            27,
            ACCENT,
            WEIGHT_REGULAR,
        )
        lecture_en = en(
            "Lecture 1-2",
            25,
            ACCENT,
            WEIGHT_REGULAR,
        )

        title_ar = ar(
            "العمليات على المصفوفات",
            52,
            WHITE,
            WEIGHT_BOLD,
        )
        title_en = en(
            "Matrix Operations",
            45,
            WHITE,
            WEIGHT_BOLD,
        )

        self._fit_width(title_ar, 6.15)
        self._fit_width(title_en, 6.15)
        title_ar.scale(0.85)
        title_en.scale(0.85)

        course_ar = ar(
            "رياضة 3 | GS203",
            31,
            WHITE,
            WEIGHT_REGULAR,
        )
        instructor_ar = ar(
            self.INSTRUCTOR_AR,
            29,
            MUTED,
            WEIGHT_REGULAR,
        )

        chapter_ar.move_to([0, 2.25, 0])

        lecture_y = 0.92
        title_y = 0.02

        place_back_to_back(
            lecture_ar,
            lecture_en,
            lecture_y,
            gap=0.28,
        )
        place_back_to_back(
            title_ar,
            title_en,
            title_y,
            gap=0.34,
        )

        lecture_ar_target = lecture_ar.get_center().copy()
        lecture_en_target = lecture_en.get_center().copy()
        title_ar_target = title_ar.get_center().copy()
        title_en_target = title_en.get_center().copy()

        course_ar.move_to([0, -1.40, 0])
        instructor_ar.move_to([0, -2.04, 0])

        seam = Line(
            [0, -0.52, 0],
            [0, 1.40, 0],
            color=MUTED,
            stroke_width=1.0,
        ).set_opacity(0.16)

        self.play(FadeIn(chapter_ar), run_time=0.55)

        start_from_center(lecture_ar, "ar", lecture_y)
        start_from_center(lecture_en, "en", lecture_y)
        start_from_center(title_ar, "ar", title_y)
        start_from_center(title_en, "en", title_y)

        self.play(
            Create(seam),
            lecture_ar.animate.move_to(lecture_ar_target).set_opacity(1),
            lecture_en.animate.move_to(lecture_en_target).set_opacity(1),
            title_ar.animate.move_to(title_ar_target).set_opacity(1),
            title_en.animate.move_to(title_en_target).set_opacity(1),
            run_time=0.90,
        )

        self.play(
            FadeIn(course_ar),
            FadeIn(instructor_ar),
            run_time=0.60,
        )
        self.stop("I01_intro")

        divider = Line(
            [-6.65, 2.80, 0],
            [6.65, 2.80, 0],
            stroke_width=0.9,
            color=MUTED,
        ).set_opacity(0.16)

        chapter_target = chapter_ar.copy().scale(0.72)
        chapter_target.to_corner(UR, buff=0.45)
        chapter_target.set_y(3.42)

        lecture_target = lecture_ar.copy().scale(0.72)
        title_target = title_ar.copy().scale(0.30 / 0.85)
        dash_target = en("—", 18, MUTED, WEIGHT_REGULAR)

        right_second_line = VGroup(
            title_target,
            dash_target,
            lecture_target,
        ).arrange(RIGHT, buff=0.16)
        right_second_line.to_edge(RIGHT, buff=0.45)
        right_second_line.set_y(3.08)

        course_target = course_ar.copy().scale(0.55)
        instructor_target = instructor_ar.copy().scale(0.58)

        course_target.to_edge(LEFT, buff=0.45)
        course_target.set_y(3.42)

        instructor_target.to_edge(LEFT, buff=0.45)
        instructor_target.set_y(3.08)

        dash_target.set_opacity(0)
        self.add(dash_target)

        self.play(
            FadeOut(lecture_en),
            FadeOut(title_en),
            FadeOut(seam),
            chapter_ar.animate.scale(0.72).move_to(chapter_target),
            lecture_ar.animate.scale(0.72).move_to(lecture_target),
            title_ar.animate.scale(0.30 / 0.85).move_to(title_target),
            course_ar.animate.scale(0.55).move_to(course_target),
            instructor_ar.animate.scale(0.58).move_to(instructor_target),
            dash_target.animate.set_opacity(1),
            Create(divider),
            run_time=1.15,
        )

        right_header = VGroup(
            chapter_ar,
            VGroup(title_ar, dash_target, lecture_ar),
        )
        left_header = VGroup(course_ar, instructor_ar)
        self.header = VGroup(
            left_header,
            right_header,
            divider,
        ).set_z_index(20)

        self.remove(
            chapter_ar,
            lecture_ar,
            title_ar,
            course_ar,
            instructor_ar,
            dash_target,
            divider,
        )
        self.add(self.header)
        self.stop("I02_header")

    # ============================================================
    # C — SCALAR MULTIPLICATION
    # ============================================================
    def scalar_multiplication(self):
        self.clean(keep=(self.header,))
        self.definition("ضرب مصفوفة في كمية قياسية")
        definition = self.definition_note(
            "يتم حاصل ضرب المصفوفة في كمية قياسية بضرب العدد في كل عناصر المصفوفة.",
            size=27,
            max_width=12.3,
            max_height=0.8,
        )
        self.show(definition)
        self.teaching_pause("DEFINITION_text", "definition")
        compact = MathTex("k", "A", "=", font_size=42)
        compact[0].set_color(COEFFICIENT)
        values = [
            [r"a_{11}", r"a_{12}", r"\cdots", r"a_{1n}"],
            [r"a_{21}", r"a_{22}", r"\cdots", r"a_{2n}"],
            [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
            [r"a_{m1}", r"a_{m2}", r"\cdots", r"a_{mn}"],
        ]
        generic = matrix(values, x=1.2, y=-0.50, size=27, h_buff=0.54, v_buff=0.30)
        compact.next_to(generic, LEFT, buff=0.35)
        VGroup(compact, generic).move_to([0, -0.50, 0])
        self.show(compact, generic)
        guide = None
        for i in range(4):
            for j in range(4):
                if not values[i][j].startswith("a_"):
                    continue
                cell = generic.cell(i, j)
                box = highlight(cell, ACCENT, buff=0.07)
                if guide is None:
                    guide = box
                    self.play(Create(guide), run_time=0.22)
                else:
                    self.play(Transform(guide, box), run_time=0.28)
                product = MathTex("k", values[i][j], font_size=27).move_to(cell)
                product[0].set_color(COEFFICIENT)
                self.play(
                    TransformFromCopy(compact[0], product[0]),
                    Transform(cell, product[1]),
                    run_time=0.45,
                )
                self.remove(product[0])
                cell.become(product)
                self.wait(0.16)
        self.play(FadeOut(guide), run_time=0.35)
        rule = math(r"kA=[ka_{ij}]_{m\times n}", 36).move_to([0, -2.60, 0])
        self.play(Write(rule), run_time=0.65)
        self.stop("S01_definition")

    def example_one(self):
        self.clean(keep=(self.header,))
        self.example(1, "ضرب مصفوفة في كمية قياسية")
        A = matrix(
            [[5, 1, 3], [-1, 0, 8], [2, 3, 4]],
            x=-3.35,
            y=-0.15,
            size=37,
            h_buff=0.50,
            v_buff=0.40,
        )
        R = matrix(
            [[15, 3, 9], [-3, 0, 24], [6, 9, 12]],
            x=3.10,
            y=-0.15,
            size=37,
            h_buff=0.50,
            v_buff=0.40,
        )
        R.entries.set_opacity(0)
        scalar = math("3", 48, COEFFICIENT).next_to(A, LEFT, buff=0.35)
        labA = VGroup()
        labR = VGroup()
        equals = math("=", 44).move_to((A.get_right() + R.get_left()) / 2)
        self.show(A, R, scalar, labA, labR, equals)
        self.stop("S02_example1_setup")
        guides = None
        for i in range(3):
            for j in range(3):
                boxes = VGroup(
                    highlight(A.cell(i, j), ACCENT, 0.07),
                    highlight(R.cell(i, j), COEFFICIENT, 0.07),
                )
                if guides is None:
                    guides = boxes
                    self.play(Create(guides), run_time=0.25)
                else:
                    self.play(Transform(guides, boxes), run_time=0.30)
                eq = MathTex(
                    "3",
                    r"\cdot",
                    "(" + A.values[i][j] + ")",
                    "=",
                    R.values[i][j],
                    font_size=36,
                ).move_to([0, -2.65, 0])
                panel = self._calculation_panel(eq)
                self.play(FadeIn(panel), run_time=0.18)
                eq[0].set_color(COEFFICIENT)
                self.play(
                    TransformFromCopy(scalar, eq[0]),
                    Write(eq[1]),
                    TransformFromCopy(A.cell(i, j), eq[2]),
                    run_time=0.55,
                )
                self.play(Write(eq[3:]), run_time=0.40)
                self.wait(0.25)
                self._land_value(eq[-1], R.cell(i, j))
                self.teaching_pause(f"S02_example1_entry_{i+1}{j+1}")
                self.play(FadeOut(eq), FadeOut(panel), run_time=0.22)
        self.play(FadeOut(guides), run_time=0.25)
        self.stop("S02_example1_result")

    def addition_subtraction(self):
        self.clean(keep=(self.header,))
        self.definition("جمع أو طرح مصفوفتين")
        definition = self.definition_note(
            "عملية جمع أو طرح مصفوفتين تكون معرفة فقط إذا كانتا المصفوفتان من نفس النوع.",
            size=27,
            max_width=11.8,
            max_height=0.95,
        )
        self.show(definition)
        self.teaching_pause("DEFINITION_text", "definition")
        values = lambda x: [
            [rf"{x}_{{11}}", r"\cdots", rf"{x}_{{1n}}"],
            [r"\vdots", r"\ddots", r"\vdots"],
            [rf"{x}_{{m1}}", r"\cdots", rf"{x}_{{mn}}"],
        ]
        A = matrix(values("a"), x=-3.0, y=-0.35, size=32, h_buff=0.5, v_buff=0.35)
        B = matrix(values("b"), x=3.0, y=-0.35, size=32, h_buff=0.5, v_buff=0.35)
        labels = VGroup(
            math("A=", 30).next_to(A, LEFT, buff=0.18),
            math("B=", 30).next_to(B, LEFT, buff=0.18),
        )
        self.show(A, B, labels)
        rows = VGroup(uniform_row_box(A, 0, WARM), uniform_row_box(B, 0, WARM))
        cols = VGroup(uniform_col_box(A, 0, ACCENT), uniform_col_box(B, 0, ACCENT))
        row_note = ar("نفس عدد الصفوف", 27, WARM).move_to([0, -2.15, 0])
        col_note = ar("نفس عدد الأعمدة", 27, ACCENT).move_to([0, -2.78, 0])
        self.play(Create(rows), FadeIn(row_note), run_time=0.45)
        self.play(
            Transform(
                rows, VGroup(uniform_row_box(A, 2, WARM), uniform_row_box(B, 2, WARM))
            ),
            run_time=0.65,
        )
        self.teaching_pause("A01_same_rows")
        self.play(
            FadeOut(rows),
            FadeIn(col_note),
            Create(cols),
            run_time=0.45,
        )
        self.play(
            Transform(
                cols,
                VGroup(uniform_col_box(A, 2, ACCENT), uniform_col_box(B, 2, ACCENT)),
            ),
            run_time=0.65,
        )
        self.stop("A01_condition")
        self.play(FadeOut(cols), FadeOut(labels), run_time=0.3)
        result = matrix(
            [
                [r"a_{11}\pm b_{11}", r"\cdots", r"a_{1n}\pm b_{1n}"],
                [r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{m1}\pm b_{m1}", r"\cdots", r"a_{mn}\pm b_{mn}"],
            ],
            size=26,
            h_buff=0.40,
            v_buff=0.35,
        )
        plus, equals = math(r"\pm", 32), math("=", 32)
        targets = VGroup(A.copy(), plus, B.copy(), equals, result).arrange(
            RIGHT, buff=0.30
        )
        self._fit_width(targets, 12.0)
        targets.move_to([0, -0.35, 0])
        self.play(Transform(A, targets[0]), Transform(B, targets[2]), run_time=0.75)
        self.show(plus, equals, result)
        result_name = math(r"A\pm B", 28).next_to(result, UP, buff=0.22)
        self.show(result_name, time=0.25)
        pair = VGroup(
            highlight(A.cell(0, 0)),
            highlight(B.cell(0, 0)),
            highlight(result.cell(0, 0), COEFFICIENT),
        )
        entry_rule = math(r"a_{11}\pm b_{11}", 30).move_to([-3.1, 1.10, 0])
        self.play(Create(pair), Write(entry_rule), run_time=0.5)
        for i, j in [(0, 2), (2, 2)]:
            new = VGroup(
                highlight(A.cell(i, j)),
                highlight(B.cell(i, j)),
                highlight(result.cell(i, j), COEFFICIENT),
            )
            self.play(
                Transform(pair, new),
                Transform(
                    entry_rule, result.cell(i, j).copy().scale(1.35).move_to(entry_rule)
                ),
                run_time=0.65,
            )
        self.play(FadeOut(pair), FadeOut(entry_rule), run_time=0.3)
        general = math(r"A\pm B=[a_{ij}\pm b_{ij}]_{m\times n}", 28).move_to(
            [0, -3.35, 0]
        )
        self.play(Write(general), run_time=0.65)
        self.stop("A01_general_sum")

    def example_two(self):
        self.clean(keep=(self.header,))
        self.example(2, "جمع وطرح مصفوفتين")
        for factor, sign, values, tag in [
            (1, "+", [[7, 0], [5, 9], [-5, 5]], "A02_addition"),
            (2, "-", [[-4, 9], [-5, 15], [14, 7]], "A03_twoA_minus_B"),
        ]:
            # Word errata: 3+(-8)=-5, and 8-1=7 (not +5 and 9).
            if factor == 2:
                self.clean(keep=(self.header, self.heading))
            A = matrix([[1, 3], [0, 8], [3, 4]], size=38, h_buff=0.55, v_buff=0.42)
            B = matrix([[6, -3], [5, 1], [-8, 1]], size=38, h_buff=0.55, v_buff=0.42)
            C = matrix(values, size=38, h_buff=0.55, v_buff=0.42)
            C.entries.set_opacity(0)
            op, eqsign = math(sign, 44), math("=", 44)
            left = VGroup(A)
            scalar = math("2", 43, COEFFICIENT)
            if factor == 2:
                left = VGroup(scalar, A).arrange(RIGHT, buff=0.2)
            expression = (
                VGroup(left, op, B, eqsign, C)
                .arrange(RIGHT, buff=0.58)
                .move_to([0, -0.12, 0])
            )
            names = VGroup(
                math("A", 30).next_to(A, UP, buff=0.23),
                math("B", 30).next_to(B, UP, buff=0.23),
                math("A+B" if factor == 1 else "2A-B", 30).next_to(C, UP, buff=0.23),
            )
            dims = VGroup(
                *[
                    self._dimension_badge(r"3\times2", ACCENT, 26).next_to(
                        m, DOWN, buff=0.3
                    )
                    for m in (A, B)
                ]
            )
            self.show(expression, names, dims)
            self.play(Indicate(dims[0]), Indicate(dims[1]), run_time=0.6)
            self.stop(tag + "_setup")
            guides = None
            for i in range(3):
                for j in range(2):
                    boxes = VGroup(
                        highlight(A.cell(i, j), ACCENT, 0.07),
                        highlight(B.cell(i, j), ACCENT, 0.07),
                        highlight(C.cell(i, j), COEFFICIENT, 0.07),
                    )
                    if guides is None:
                        guides = boxes
                        self.play(Create(guides), run_time=0.25)
                    else:
                        self.play(Transform(guides, boxes), run_time=0.3)
                    av, bv, cv = A.values[i][j], B.values[i][j], C.values[i][j]
                    detailed = i * 2 + j < 3
                    if factor == 1:
                        calc = MathTex(av, "+", "(" + bv + ")", "=", cv, font_size=36)
                        tail = calc[3:]
                    else:
                        calc = MathTex(
                            "2",
                            r"\cdot",
                            "(" + av + ")",
                            "-",
                            "(" + bv + ")",
                            "=",
                            cv,
                            font_size=36,
                        )
                        calc[0].set_color(COEFFICIENT)
                        tail = calc[5:]
                    calc.move_to([0, -2.75, 0])
                    panel = self._calculation_panel(calc)
                    self.play(FadeIn(panel), run_time=0.18)
                    if detailed:
                        if factor == 1:
                            self.play(
                                TransformFromCopy(A.cell(i, j), calc[0]),
                                Write(calc[1]),
                                TransformFromCopy(B.cell(i, j), calc[2]),
                                run_time=0.55,
                            )
                        else:
                            self.play(
                                TransformFromCopy(scalar, calc[0]),
                                Write(calc[1]),
                                TransformFromCopy(A.cell(i, j), calc[2]),
                                run_time=0.45,
                            )
                            self.play(
                                Write(calc[3]),
                                TransformFromCopy(B.cell(i, j), calc[4]),
                                run_time=0.4,
                            )
                        self.play(Write(tail), run_time=0.4)
                        self.wait(0.2)
                    else:
                        self.play(FadeIn(calc), run_time=0.22)
                    self._land_value(
                        calc[-1], C.cell(i, j), run_time=0.5 if detailed else 0.28
                    )
                    self.teaching_pause(tag + f"_entry_{i+1}{j+1}")
                    self.play(
                        FadeOut(calc),
                        FadeOut(panel),
                        run_time=0.22 if detailed else 0.15,
                    )
            self.play(FadeOut(guides), run_time=0.25)
            self.stop(tag)

    def addition_properties(self):
        self.clean(keep=(self.header,))
        self.definition("خصائص جمع وطرح المصفوفات")
        av = r"\begin{bmatrix}1&3\\0&8\end{bmatrix}"
        bv = r"\begin{bmatrix}6&-3\\5&1\end{bmatrix}"
        total = r"\begin{bmatrix}7&0\\5&9\end{bmatrix}"
        diff = r"\begin{bmatrix}-5&6\\-5&7\end{bmatrix}"
        revdiff = r"\begin{bmatrix}5&-6\\5&-7\end{bmatrix}"
        divider = Line(
            [0, 1.9, 0], [0, -2.6, 0], color=MUTED, stroke_width=1
        ).set_opacity(0.18)
        add_title = ar("الجمع عملية تبديلية", 27, WHITE, WEIGHT_BOLD).move_to(
            [3.65, 1.62, 0]
        )
        sub_title = ar("الطرح عملية لا تبديلية", 27, WHITE, WEIGHT_BOLD).move_to(
            [-3.55, 1.62, 0]
        )
        add_formula = math("A+B=B+A", 40, ACCENT).move_to([3.5, 0.82, 0])
        sub_formula = math(r"A-B\neq B-A", 40, WARM).move_to([-3.5, 0.82, 0])

        def expression(op, result, x):
            g = VGroup(*[math(t, 28) for t in [av, op, bv, "=", result]]).arrange(
                RIGHT, buff=0.23
            )
            self._fit_width(g, 5.8)
            return g.move_to([x, -0.35, 0])

        add_num = expression("+", total, 3.5)
        sub_num = expression("-", diff, -3.5)
        self.show(add_title, sub_title, divider, add_formula, sub_formula)
        self.teaching_pause("AP01_formulas")
        self.show(add_num, sub_num)
        self.stop("AP01_original_order")
        add_copy, sub_copy = add_num.copy(), sub_num.copy()
        self.play(
            TransformFromCopy(add_num, add_copy),
            TransformFromCopy(sub_num, sub_copy),
            run_time=0.4,
        )
        self.play(
            add_copy.animate.shift(DOWN * 1.65),
            sub_copy.animate.shift(DOWN * 1.65),
            run_time=0.65,
        )
        self.play(
            Swap(add_copy[0], add_copy[2], path_arc=PI / 2),
            Swap(sub_copy[0], sub_copy[2], path_arc=PI / 2),
            run_time=1.1,
        )
        reverse = math(revdiff, 28).match_height(sub_copy[-1]).move_to(sub_copy[-1])
        self.play(Transform(sub_copy[-1], reverse), run_time=0.4)
        self.play(
            Indicate(add_copy[-1], color=ACCENT),
            Indicate(sub_copy[-1], color=WARM),
            run_time=0.65,
        )
        self.stop("AP01_commutativity")
        self.play(
            FadeOut(
                VGroup(
                    add_title,
                    sub_title,
                    divider,
                    add_num,
                    sub_num,
                    add_copy,
                    sub_copy,
                    add_formula,
                    sub_formula,
                )
            ),
            run_time=0.35,
        )
        # The next properties share one formula scale and appear progressively.
        closure = (
            ar("عملية الجمع أو الطرح مغلقة.", 25, WHITE, WEIGHT_BOLD)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.65)
        )
        f = math(
            r"[a_{ij}]_{m\times n}\pm[b_{ij}]_{m\times n}=[a_{ij}\pm b_{ij}]_{m\times n}",
            36,
        ).move_to([0, 0.35, 0])
        self._fit_width(f, 11.8)
        dims = MathTex(
            r"m\times n", r"\longrightarrow", r"m\times n", font_size=36
        ).move_to([0, -1.2, 0])
        self.show(closure, f)
        self.teaching_pause("AP02_closure_formula")
        self.show(dims[:2])
        self.play(TransformFromCopy(dims[0], dims[2]), run_time=0.65)
        self.pulse(dims[2])
        self.stop("AP02_closure")
        self.play(FadeOut(VGroup(closure, f, dims)), run_time=0.3)
        assoc = (
            ar("عملية الجمع تجميعية.", 25, WHITE, WEIGHT_BOLD)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.65)
        )
        f = MathTex(
            "(",
            "A",
            "+",
            "B",
            ")",
            "+",
            "C",
            "=",
            "A",
            "+",
            "(",
            "B",
            "+",
            "C",
            ")",
            font_size=36,
        ).move_to([0, 0.25, 0])
        self.show(assoc, f)
        self.teaching_pause("AP02_associativity_formula")
        left = Brace(VGroup(*f[:5]), DOWN, color=WARM)
        right = Brace(VGroup(*f[10:]), DOWN, color=ACCENT)
        self.play(GrowFromCenter(left), run_time=0.45)
        self.play(TransformFromCopy(left, right), run_time=0.65)
        self.pulse(VGroup(f[1], f[3], f[6], f[8], f[11], f[13]))
        self.stop("AP02_associativity")
        self.play(FadeOut(VGroup(assoc, f, left, right)), run_time=0.3)
        dist = (
            ar("خاصية التوزيع.", 25, WHITE, WEIGHT_BOLD)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.65)
        )
        f = MathTex(
            "k", "(", "A", "+", "B", ")", "=", "k", "A", "+", "k", "B", font_size=36
        ).move_to([0, 0.35, 0])
        f[0].set_color(COEFFICIENT)
        f[7].set_color(COEFFICIENT)
        f[10].set_color(COEFFICIENT)
        self.show(dist, f)
        self.teaching_pause("AP02_distributive_f_formula")
        self.play(
            TransformFromCopy(f[0], f[7]),
            TransformFromCopy(f[0], f[10]),
            Write(f[8:10]),
            Write(f[11]),
            run_time=0.8,
        )
        self.teaching_pause("AP02_distributive_f_explanation")
        g = MathTex(
            "(",
            "k_1",
            "+",
            "k_2",
            ")",
            "A",
            "=",
            "k_1",
            "A",
            "+",
            "k_2",
            "A",
            font_size=36,
        ).move_to([0, -1.0, 0])
        self.show(g)
        self.teaching_pause("AP02_distributive_g_formula")
        self.play(
            TransformFromCopy(g[5], g[8]),
            TransformFromCopy(g[5], g[11]),
            Write(g[7]),
            Write(g[9:11]),
            run_time=0.8,
        )
        self.stop("AP02_distributive")

    def zero_and_additive_inverse(self):
        self.clean(keep=(self.header,))
        self.definition("المصفوفة الصفرية والمعكوس الجمعي")
        zero_def = self.definition_note(
            "المصفوفة الصفرية هي مصفوفة جميع عناصرها أصفار، وتسمى أيضًا مصفوفة المحايد الجمعي.",
            size=26,
            max_width=12.0,
            max_height=0.8,
        )
        O2, l2 = self._matrix_with_label(
            r"O_{2\times2}", [[0, 0], [0, 0]], -3.9, -0.2, size=36
        )
        O32, l32 = self._matrix_with_label(
            r"O_{3\times2}", [[0, 0], [0, 0], [0, 0]], 0.0, -0.2, size=34, v_buff=0.34
        )
        notation = math(r"O_{m\times n}=[o_{ij}],\quad o_{ij}=0", 30).move_to(
            [3.6, -0.2, 0]
        )
        self._fit_width(notation, 4.0)
        identity_add = math("A+O=O+A=A", 39, ACCENT).move_to([0, -2.0, 0])
        compatible = ar("بشرط تحقق عملية الجمع", 23, MUTED).move_to([0, -2.65, 0])
        self.show(zero_def)
        self.teaching_pause("Z01_definition_text")
        self.show(notation)
        self.teaching_pause("Z01_notation")
        self.show(O2, l2, O32, l32, identity_add, compatible)
        self.stop("Z01_zero_matrix")
        self.play(
            FadeOut(
                VGroup(zero_def, O2, l2, O32, l32, notation, identity_add, compatible)
            ),
            run_time=0.35,
        )
        A = matrix([[6, -3], [5, 1]], size=36)
        negA = matrix([[-6, 3], [-5, -1]], size=36)
        O = matrix([[0, 0], [0, 0]], size=36)
        # Names sit beside the matrices in a separate given-matrices line.
        labA, labN, labO = math("A=", 30), math("-A=", 30), math("O=", 30)
        given = (
            VGroup(labA, A, labN, negA, labO, O)
            .arrange(RIGHT, buff=0.22)
            .move_to([0, -0.1, 0])
        )
        # Add separation between the three labelled examples.
        self._fit_width(given, 11.8)
        relation = math("A+(-A)=(-A)+A=O", 37, ACCENT).move_to([0, -1.85, 0])
        O.entries.set_opacity(0)
        self.show(relation)
        self.teaching_pause("Z02_inverse_formula")
        self.show(given)
        for i in range(2):
            for j in range(2):
                guides = VGroup(
                    highlight(A.cell(i, j)),
                    highlight(negA.cell(i, j)),
                    highlight(O.cell(i, j), COEFFICIENT),
                )
                calc = MathTex(
                    A.values[i][j],
                    "+",
                    "(" + negA.values[i][j] + ")",
                    "=",
                    "0",
                    font_size=32,
                ).move_to([0, -2.85, 0])
                panel = self._calculation_panel(calc)
                self.play(
                    FadeIn(panel),
                    Create(guides),
                    TransformFromCopy(A.cell(i, j), calc[0]),
                    Write(calc[1]),
                    TransformFromCopy(negA.cell(i, j), calc[2]),
                    run_time=0.45,
                )
                self.play(Write(calc[3:]), run_time=0.3)
                self._land_value(calc[-1], O.cell(i, j))
                self.teaching_pause(f"Z02_entry_{i+1}{j+1}")
                self.play(FadeOut(calc), FadeOut(panel), FadeOut(guides), run_time=0.2)
        self.stop("Z02_additive_inverse")

    def _dimension_check(
        self, left, right, left_name="A", right_name="B", output_name="AB"
    ):
        valid = left[1] == right[0]
        da = MathTex(str(left[0]), r"\times", str(left[1]), font_size=48).move_to(
            [-3.6, -0.4, 0]
        )
        db = MathTex(str(right[0]), r"\times", str(right[1]), font_size=48).move_to(
            [0, -0.4, 0]
        )
        names = VGroup(
            math(left_name, 34).next_to(da, UP, buff=0.3),
            math(right_name, 34).next_to(db, UP, buff=0.3),
        )
        times = math(r"\times", 36).move_to([-1.8, -0.4, 0])
        self.show(da, db, names, times)
        self.teaching_pause(f"DIM_{left_name}_{right_name}_{valid}_types")
        guides = VGroup(
            highlight(da[2], ACCENT if valid else DELETE),
            highlight(db[0], ACCENT if valid else DELETE),
        )
        inner = MathTex(
            str(left[1]),
            "=" if valid else r"\neq",
            str(right[0]),
            font_size=40,
            color=ACCENT if valid else DELETE,
        ).move_to([-1.8, -1.4, 0])
        self.play(
            Create(guides),
            TransformFromCopy(da[2], inner[0]),
            Write(inner[1]),
            TransformFromCopy(db[0], inner[2]),
            run_time=0.75,
        )
        self.wait(0.3)
        self.teaching_pause(f"DIM_{left_name}_{right_name}_{valid}_inner_condition")
        output = VGroup()
        if valid:
            dc = MathTex(str(left[0]), r"\times", str(right[1]), font_size=48).move_to(
                [3.6, -0.4, 0]
            )
            lab = math(output_name, 34).next_to(dc, UP, buff=0.3)
            equals = math("=", 36).move_to([1.8, -0.4, 0])
            self.play(
                FadeIn(equals),
                FadeIn(lab),
                TransformFromCopy(da[0], dc[0]),
                Write(dc[1]),
                TransformFromCopy(db[2], dc[2]),
                run_time=0.8,
            )
            note = ar("نوع المصفوفة الناتجة", 25, COEFFICIENT).next_to(
                dc, DOWN, buff=0.45
            )
            self.show(note)
            output = VGroup(dc, lab, equals, note)
        else:
            fail = ar("غير معرفة", 31, DELETE).move_to([3.6, -0.85, 0])
            product = math(output_name, 34).move_to([3.6, 0.0, 0])
            self.show(product, fail)
            output = VGroup(product, fail)
        return VGroup(da, db, names, times, guides, inner, output)

    def matrix_multiplication(self):
        self.clean(keep=(self.header,))
        self.definition("ضرب المصفوفات")
        condition = self.definition_note(
            "عملية ضرب مصفوفتين تكون معرفة فقط إذا كان عدد أعمدة المصفوفة الأولى يساوي عدد صفوف المصفوفة الثانية.",
            size=26,
            max_width=11.8,
            max_height=0.95,
        )
        self.show(condition)
        self.teaching_pause("CONDITION_text", "definition")
        valid = self._dimension_check(("m", "n"), ("n", "p"))
        self.stop("M01_condition")
        self.teaching_loop(VGroup(valid[0][2], valid[1][0]), "M01_inner_dimensions", ACCENT)
        self.play(FadeOut(valid), run_time=0.35)
        invalid = self._dimension_check(("m", "n"), ("p", "q"))
        self.stop("M01_invalid")
        self.play(FadeOut(invalid), FadeOut(condition), run_time=0.35)
        method = self.definition_note(
            "تتم العملية بضرب كل صف من صفوف المصفوفة الأولى في كل عمود من أعمدة المصفوفة الثانية.",
            size=26,
            max_width=11.8,
            max_height=0.95,
        )
        A = matrix(
            [
                [r"a_{11}", r"a_{12}", r"\cdots", r"a_{1n}"],
                [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{i1}", r"a_{i2}", r"\cdots", r"a_{in}"],
                [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{m1}", r"a_{m2}", r"\cdots", r"a_{mn}"],
            ],
            x=-3.0,
            y=-0.5,
            size=28,
            h_buff=0.4,
            v_buff=0.23,
        )
        B = matrix(
            [
                [r"b_{11}", r"\cdots", r"b_{1j}", r"\cdots", r"b_{1p}"],
                [r"b_{21}", r"\cdots", r"b_{2j}", r"\cdots", r"b_{2p}"],
                [r"\vdots", r"\ddots", r"\vdots", r"\ddots", r"\vdots"],
                [r"b_{n1}", r"\cdots", r"b_{nj}", r"\cdots", r"b_{np}"],
            ],
            x=2.7,
            y=-0.5,
            size=28,
            h_buff=0.38,
            v_buff=0.28,
        )
        la = math("A=", 30).next_to(A, LEFT, buff=0.17)
        lb = math("B=", 30).next_to(B, LEFT, buff=0.17)
        self.show(method, A, B, la, lb)
        row, col = uniform_row_box(A, 2, WARM), uniform_col_box(B, 2, ACCENT)
        self.play(Create(row), Create(col), run_time=0.5)
        eq = MathTex(
            r"c_{ij}",
            "=",
            r"a_{i1}",
            r"b_{1j}",
            "+",
            r"a_{i2}",
            r"b_{2j}",
            r"+\cdots+",
            r"a_{in}",
            r"b_{nj}",
            font_size=32,
        ).move_to([0, -2.55, 0])
        self.show(eq[:2], time=0.3)
        for k, (ai, bi, offset) in enumerate([(0, 0, 2), (1, 1, 5), (3, 3, 8)]):
            if k:
                self.play(Write(eq[4 if k == 1 else 7]), run_time=0.3)
            self.play(
                TransformFromCopy(A.cell(2, ai), eq[offset].set_color(WARM)),
                TransformFromCopy(B.cell(bi, 2), eq[offset + 1].set_color(ACCENT)),
                run_time=0.65,
            )
            self.wait(0.25)
        self.stop("M02_row_column")
        summation = MathTex(
            r"c_{ij}", "=", r"\sum_{k=1}^{n} a_{ik}b_{kj}", font_size=32
        ).move_to(eq)
        self.play(ReplacementTransform(eq, summation), run_time=0.55)
        eq = summation
        self.stop("M02_summation")
        self.play(FadeOut(row), FadeOut(col), run_time=0.25)
        C = matrix(
            [
                [r"c_{11}", r"\cdots", r"c_{1j}", r"\cdots", r"c_{1p}"],
                [r"\vdots", r"\ddots", r"\vdots", r"\ddots", r"\vdots"],
                [r"c_{i1}", r"\cdots", r"c_{ij}", r"\cdots", r"c_{ip}"],
                [r"\vdots", r"\ddots", r"\vdots", r"\ddots", r"\vdots"],
                [r"c_{m1}", r"\cdots", r"c_{mj}", r"\cdots", r"c_{mp}"],
            ],
            size=23,
            h_buff=0.27,
            v_buff=0.22,
        )
        lc = math("=", 32)
        # Reorganize the existing sources without clearing the row-column scene.
        targets = VGroup(A.copy().scale(0.78), B.copy().scale(0.78), lc, C).arrange(
            RIGHT, buff=0.40
        )
        self._fit_width(targets, 12.0)
        targets.move_to([0, -0.55, 0])
        self.play(
            FadeOut(la),
            FadeOut(lb),
            Transform(A, targets[0]),
            Transform(B, targets[1]),
            run_time=0.75,
        )
        self.show(lc, C)
        guides = VGroup(
            uniform_row_box(A, 2, WARM),
            uniform_col_box(B, 2, ACCENT),
            highlight(C.cell(2, 2), COEFFICIENT),
        )
        self.play(Create(guides), run_time=0.3)
        self._land_value(eq[0], C.cell(2, 2), run_time=0.65)
        self.stop("M02_destination")
        self.play(FadeOut(guides), FadeOut(eq), run_time=0.3)
        symbolic = lambda x: [
            [rf"{x}_{{{i}{j}}}" for j in range(1, 4)] for i in range(1, 4)
        ]
        A3 = matrix(symbolic("a"), size=30, h_buff=0.36, v_buff=0.36)
        B3 = matrix(symbolic("b"), size=30, h_buff=0.36, v_buff=0.36)
        C3 = matrix(symbolic("c"), size=30, h_buff=0.36, v_buff=0.36)
        target3 = (
            VGroup(A3, B3, lc.copy(), C3)
            .arrange(RIGHT, buff=0.40)
            .move_to([0, -0.4, 0])
        )
        self._fit_width(target3, 12.0)
        self.play(
            ReplacementTransform(A, A3),
            ReplacementTransform(B, B3),
            ReplacementTransform(C, C3),
            Transform(lc, target3[2]),
            run_time=0.9,
        )
        guides = None
        mapping = None
        for i, j in [(0, 0), (1, 2), (2, 1)]:
            new = VGroup(
                uniform_row_box(A3, i, WARM),
                uniform_col_box(B3, j, ACCENT),
                highlight(C3.cell(i, j), COEFFICIENT),
            )
            text = MathTex(
                rf"\mathrm{{row}}\ {i+1}",
                r"\times",
                rf"\mathrm{{column}}\ {j+1}",
                r"\longrightarrow",
                rf"c_{{{i+1}{j+1}}}",
                font_size=34,
            ).move_to([0, -2.5, 0])
            if guides is None:
                guides = new
                mapping = text
                self.play(Create(guides), Write(mapping), run_time=0.55)
            else:
                self.play(
                    Transform(guides, new), Transform(mapping, text), run_time=0.65
                )
            self._land_value(
                VGroup(A3.cell(i, 0), B3.cell(0, j)), C3.cell(i, j), run_time=0.55
            )
            self.stop(f"M02_mapping_{i+1}{j+1}")
        self.play(FadeOut(guides), run_time=0.3)

    def example_three(self):
        self.clean(keep=(self.header,))
        self.example(3, "ضرب مصفوفتين")
        A = matrix([[2, 1, 5], [1, 3, 2]], size=35, h_buff=0.48, v_buff=0.42)
        B = matrix([[3, 4, 0], [-1, 2, 1], [2, 1, 4]], size=35, h_buff=0.48, v_buff=0.4)
        C = matrix([[15, 15, 21], [4, 12, 11]], size=35, h_buff=0.48, v_buff=0.42)
        C.entries.set_opacity(0)
        equals = math("=", 40)
        prefix = math("AB=", 30)
        expression = VGroup(prefix, A, B, equals, C).arrange(RIGHT, buff=0.55)
        self._fit_width(expression, 12.0)
        expression.move_to([0, -0.2, 0])
        names = VGroup(
            math("A", 28).next_to(A, UP, buff=0.20),
            math("B", 28).next_to(B, UP, buff=0.20),
        )
        # The numerical matrices precede every dimension check.
        self.show(prefix, A, B, names)
        self.stop("M03_example3_matrices")

        def badge(M, rows, cols, color=ACCENT):
            text = MathTex(str(rows), r"\times", str(cols), font_size=26, color=color)
            box = RoundedRectangle(
                width=text.width + 0.30,
                height=text.height + 0.20,
                corner_radius=0.08,
                color=color,
                stroke_width=1.4,
            )
            box.set_fill(color, opacity=0.04)
            return VGroup(box, text).next_to(M, DOWN, buff=0.30)

        dimA = badge(A, 2, 3)
        dimB = badge(B, 3, 3)
        dimC = badge(C, 2, 3, COEFFICIENT)
        self.play(
            FadeIn(dimA[0]),
            FadeIn(dimB[0]),
            TransformFromCopy(A.brackets, dimA[1]),
            TransformFromCopy(B.brackets, dimB[1]),
            run_time=0.65,
        )
        checks = VGroup(highlight(dimA[1][2], ACCENT), highlight(dimB[1][0], ACCENT))
        inner = MathTex("3", "=", "3", font_size=36, color=ACCENT).move_to(
            [0, -2.30, 0]
        )
        self.play(
            Create(checks),
            TransformFromCopy(dimA[1][2], inner[0]),
            Write(inner[1]),
            TransformFromCopy(dimB[1][0], inner[2]),
            run_time=0.65,
        )
        condition = ar("الضرب معرف لأن الأبعاد الداخلية متساوية", 25).move_to(
            [0, 1.85, 0]
        )
        self.show(condition)
        self.teaching_pause("CONDITION_text", "definition")
        self.play(
            FadeIn(C),
            FadeIn(equals),
            FadeIn(dimC[0]),
            TransformFromCopy(dimA[1][0], dimC[1][0]),
            Write(dimC[1][1]),
            TransformFromCopy(dimB[1][2], dimC[1][2]),
            run_time=0.75,
        )
        self.stop("M03_example3_dimensions")
        self.play(FadeOut(checks), FadeOut(inner), run_time=0.25)
        self.stop("M03_example3_setup")
        self.play(FadeOut(dimA), FadeOut(dimB), FadeOut(dimC), run_time=0.3)
        guides = None
        for i in range(2):
            for j in range(3):
                guides = self._product_cell_demo(
                    A,
                    B,
                    C,
                    i,
                    j,
                    guides=guides,
                    detailed=i * 3 + j < 4,
                    calculation_panel=True,
                )
        self.play(FadeOut(guides), run_time=0.3)
        self.show(dimA, dimB, dimC, time=0.3)
        self.stop("M04_example3_result")
        self.clean(keep=(self.header, self.heading))
        B2, A2 = B.copy(), A.copy()
        product = VGroup(math("BA", 34), ar("غير معرفة", 30, DELETE)).arrange(
            DOWN, buff=0.30
        )
        VGroup(B2, A2, product).arrange(RIGHT, buff=0.85).move_to([0, -0.25, 0])
        names = VGroup(
            math("B", 28).next_to(B2, UP, buff=0.20),
            math("A", 28).next_to(A2, UP, buff=0.20),
        )
        self.show(B2, A2, names)
        self.stop("M05_BA_matrices")
        dimB2, dimA2 = badge(B2, 3, 3), badge(A2, 2, 3)
        self.play(
            FadeIn(dimB2[0]),
            FadeIn(dimA2[0]),
            TransformFromCopy(B2.brackets, dimB2[1]),
            TransformFromCopy(A2.brackets, dimA2[1]),
            run_time=0.65,
        )
        checks = VGroup(highlight(dimB2[1][2], DELETE), highlight(dimA2[1][0], DELETE))
        inner = MathTex("3", r"\neq", "2", font_size=36, color=DELETE).move_to(
            [0, -2.3, 0]
        )
        self.play(
            Create(checks),
            TransformFromCopy(dimB2[1][2], inner[0]),
            Write(inner[1]),
            TransformFromCopy(dimA2[1][0], inner[2]),
            run_time=0.65,
        )
        self.show(product)
        note = ar(
            "الأبعاد الداخلية غير متساوية إذن الضرب غير معرف", 27, DELETE, WEIGHT_BOLD
        ).move_to([0, -3.0, 0])
        self.show(note)
        self.stop("M05_BA_not_defined")

    def multiplication_properties(self):
        self.clean(keep=(self.header,))
        self.definition("خصائص مهمة في ضرب المصفوفات")
        cases = [
            (
                r"\begin{bmatrix}1&2\\0&1\end{bmatrix}",
                r"\begin{bmatrix}2&0\\1&3\end{bmatrix}",
                r"\begin{bmatrix}4&6\\1&3\end{bmatrix}",
                r"\begin{bmatrix}2&4\\1&5\end{bmatrix}",
                "بصورة عامة، عملية ضرب المصفوفات عملية لا تبديلية.",
                False,
            ),
            (
                r"\begin{bmatrix}1&0\\0&2\end{bmatrix}",
                r"\begin{bmatrix}3&0\\0&4\end{bmatrix}",
                r"\begin{bmatrix}3&0\\0&8\end{bmatrix}",
                r"\begin{bmatrix}3&0\\0&8\end{bmatrix}",
                "توجد حالات خاصة يتحقق فيها التبادل.",
                True,
            ),
        ]
        for av, bv, abv, bav, statement, commutes in cases:
            note = ar(statement, 27).to_edge(RIGHT, buff=0.7).set_y(1.65)
            ab = VGroup(*[math(t, 35) for t in ["AB=", av, bv, "=", abv]]).arrange(
                RIGHT, buff=0.27
            )
            ab.move_to([0, 0.3, 0])
            self.show(note)
            self.teaching_pause("MP02_statement" if commutes else "MP01_statement")
            self.show(ab[:-1])
            self.play(Write(ab[-1]), run_time=0.6)
            self.teaching_pause("MP02_AB" if commutes else "MP01_AB")
            ba = ab.copy()
            self.play(TransformFromCopy(ab, ba), run_time=0.35)
            self.play(ba.animate.shift(DOWN * 1.55), run_time=0.6)
            self.play(Swap(ba[1], ba[2], path_arc=PI / 2), run_time=1.0)
            new_label = math("BA=", 35).match_height(ba[0]).move_to(ba[0])
            new_result = math(bav, 35).match_height(ba[-1]).move_to(ba[-1])
            self.play(
                Transform(ba[0], new_label), Transform(ba[-1], new_result), run_time=0.6
            )
            compare = math(
                "AB=BA" if commutes else r"AB\neq BA", 42, ACCENT if commutes else WARM
            ).move_to([0, -2.8, 0])
            self.play(
                Indicate(ab[-1], color=ACCENT if commutes else WARM),
                Indicate(ba[-1], color=ACCENT if commutes else WARM),
                FadeIn(compare),
                run_time=0.65,
            )
            self.stop("MP02_commuting_case" if commutes else "MP01_noncommutative")
            self.play(FadeOut(VGroup(note, ab, ba, compare)), run_time=0.35)
        line = self._rtl_mix(
            ar("فإن المصفوفتين مربعتان ومن نفس النوع،", 26),
            math("AB=BA", 32),
            ar("إذا كانت", 26),
            y=1.65,
            max_width=12.0,
        )
        line.to_edge(RIGHT, buff=0.7)
        note = (
            ar("ولكن العكس ليس صحيحًا بالضرورة.", 26)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.05)
        )
        implication = math(r"AB=BA\Longrightarrow A,B:\ n\times n", 40).move_to(
            [0, 0.0, 0]
        )
        converse = math(r"A,B:\ n\times n\ \nRightarrow\ AB=BA", 40, WARM).move_to(
            [0, -1.2, 0]
        )
        self.show(line, implication)
        self.teaching_pause("MP02_dimension_forward")
        self.show(note)
        self.play(Write(converse), run_time=0.75)
        self.stop("MP02_dimension_implication")
        self.play(FadeOut(VGroup(line, note, implication, converse)), run_time=0.35)
        note = (
            ar("الضرب عملية تجميعية.", 25, WHITE, WEIGHT_BOLD)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.65)
        )
        f = MathTex(
            "(", "A", "B", ")", "C", "=", "A", "(", "B", "C", ")", font_size=37
        ).move_to([0, 0.3, 0])
        self.show(note, f)
        self.teaching_pause("MP03_associativity_formula")
        left = Brace(VGroup(*f[:4]), DOWN, color=WARM)
        right = Brace(VGroup(*f[7:]), DOWN, color=ACCENT)
        self.play(GrowFromCenter(left), run_time=0.4)
        self.play(TransformFromCopy(left, right), run_time=0.65)
        self.stop("MP03_associativity")
        self.play(FadeOut(VGroup(note, f, left, right)), run_time=0.3)
        note = (
            ar("خاصية التوزيع.", 25, WHITE, WEIGHT_BOLD)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.65)
        )
        f = MathTex("k", "(AB)", "=", "(kA)B", "=", "A(kB)", font_size=37).move_to(
            [0, 0.55, 0]
        )
        self.show(note, f)
        self.teaching_pause("MP03_distributive_f_formula")
        self.play(
            TransformFromCopy(f[:2], f[3]),
            Write(f[4]),
            TransformFromCopy(f[:2], f[5]),
            run_time=0.8,
        )
        self.teaching_pause("MP03_distributive_f_explanation")
        g = MathTex(
            "A",
            "(",
            "B",
            r"\pm",
            "C",
            ")",
            "=",
            "A",
            "B",
            r"\pm",
            "A",
            "C",
            font_size=37,
        ).move_to([0, -0.55, 0])
        self.show(g)
        self.teaching_pause("MP03_distributive_g_formula")
        self.play(
            TransformFromCopy(g[0], g[7]),
            TransformFromCopy(g[0], g[10]),
            Write(g[8:10]),
            Write(g[11]),
            run_time=0.8,
        )
        self.teaching_pause("MP03_distributive_g_explanation")
        h = MathTex(
            "(",
            "B",
            r"\pm",
            "C",
            ")",
            "A",
            "=",
            "B",
            "A",
            r"\pm",
            "C",
            "A",
            font_size=37,
        ).move_to([0, -1.65, 0])
        self.show(h)
        self.teaching_pause("MP03_distributive_h_formula")
        self.play(
            TransformFromCopy(h[5], h[8]),
            TransformFromCopy(h[5], h[11]),
            Write(h[7]),
            Write(h[9:11]),
            run_time=0.8,
        )
        self.stop("MP03_distributive")

    def identity_and_zero(self):
        self.clean(keep=(self.header,))
        self.definition("المصفوفة الوحدة والمحايد الضربي")

        definition = self.definition_note(
            "المصفوفة الوحدة هي مصفوفة مربعة تكون فيها جميع عناصر القطر الرئيسي تساوي واحدًا وباقي عناصرها أصفار.",
            size=26,
            max_width=5.30,
            max_height=1.95,
        )

        I2 = matrix(
            [[1, 0], [0, 1]],
            x=-4.15,
            y=0.10,
            size=38,
        )
        I2_label = math(
            r"I_2=",
            35,
            WHITE,
        ).next_to(I2, LEFT, buff=0.20)

        I3 = matrix(
            [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
            x=-0.70,
            y=0.10,
            size=31,
            h_buff=0.42,
            v_buff=0.35,
        )
        I3_label = math(
            r"I_3=",
            34,
            WHITE,
        ).next_to(I3, LEFT, buff=0.20)

        identity_rule = math(
            r"I_n=[a_{ij}]_{n\times n},\qquad "
            r"a_{ij}=\begin{cases}1&i=j\\0&i\neq j\end{cases}",
            32,
            WHITE,
        ).move_to([-2.40, -1.72, 0])
        self._fit_width(identity_rule, 7.8)

        self.show(definition)
        self.teaching_pause("I03_definition_text")
        self.show(identity_rule)
        self.teaching_pause("I03_definition_formula")
        self.show(I2, I2_label, I3, I3_label)

        diag_boxes = VGroup(
            *[
                SurroundingRectangle(
                    I3.cell(i, i),
                    color=COEFFICIENT,
                    stroke_width=1.8,
                    buff=0.05,
                )
                for i in range(3)
            ]
        )
        self.play(Create(diag_boxes), run_time=0.40)

        self.stop("I03_identity_matrix")

        self.play(
            FadeOut(
                VGroup(
                    definition,
                    I2,
                    I2_label,
                    I3,
                    I3_label,
                    identity_rule,
                    diag_boxes,
                )
            ),
            run_time=0.35,
        )

        identity_note = ar(
            "ضرب أي مصفوفة في مصفوفة الوحدة ينتج المصفوفة نفسها بشرط تحقق عملية الضرب.",
            26,
            WHITE,
            WEIGHT_REGULAR,
        )
        self._fit_width(identity_note, 12.0)
        identity_note.to_edge(RIGHT, buff=0.68).set_y(1.65)
        identity_formula = math(r"AI_n=I_mA=A", 44, ACCENT).move_to([0, 0.65, 0])
        zero_note = ar(
            "ضرب أي مصفوفة في المصفوفة الصفرية ينتج مصفوفة صفرية، بشرط تحقق عملية الضرب.",
            26,
            WHITE,
            WEIGHT_REGULAR,
        )
        self._fit_width(zero_note, 12.0)
        zero_note.to_edge(RIGHT, buff=0.68).set_y(-0.6)
        zero_formula = math(r"AO=OA=O", 44, COEFFICIENT).move_to([0, -1.6, 0])
        self.show(identity_note, identity_formula)
        self.teaching_pause("I04_identity_property")
        self.show(zero_note, zero_formula)
        self.stop("I04_identity_zero_properties")

    # ============================================================
    # M — MATRIX POWERS (approved; preserved)
    # ============================================================
    def matrix_powers(self):
        self.clean(keep=(self.header,))
        self.definition("قوى المصفوفة")
        definition = self.definition_note(
            "قوى المصفوفة للأسس الصحيحة غير السالبة تكون معرفة فقط إذا كانت المصفوفة مربعة.",
            size=26,
            max_width=11.8,
            max_height=0.95,
        )
        self.show(definition)
        self.teaching_pause("DEFINITION_text", "definition")
        zero = math(r"A^0=I", 40).move_to([0, 0.65, 0])
        square = MathTex(r"A^2", "=", "A", "A", font_size=42).move_to([0, -0.35, 0])
        cube = MathTex(r"A^3", "=", "(", "A", "A", ")", "A", font_size=42).move_to(
            [0, -1.4, 0]
        )
        self.show(zero)
        self.teaching_pause("PW01_zero")
        self.show(square[:3])
        self.play(TransformFromCopy(square[2], square[3]), run_time=0.65)
        self.teaching_pause("PW01_square")
        self.show(cube[:3])
        self.play(
            TransformFromCopy(square[2:], cube[3:5]), Write(cube[5]), run_time=0.65
        )
        self.play(TransformFromCopy(square[2], cube[6]), run_time=0.65)
        self.teaching_pause("PW01_cube")
        cube_rule = math(r"A^3=(AA)A=AAA=A^2A=AA^2", 38).move_to([0, -2.55, 0])
        self.play(Write(cube_rule), run_time=0.8)
        self.stop("PW01_repeated_multiplication")
        self.clean(keep=(self.header, self.heading))
        rules = (
            VGroup(
                math(
                    r"A^k=\underbrace{AA\cdots A}_{k\ \mathrm{times}},\quad k\ge2", 40
                ),
                math(r"A^rA^s=A^sA^r=A^{r+s}", 38),
                math(r"(A^r)^s=A^{rs}", 38),
            )
            .arrange(DOWN, buff=0.65)
            .move_to([0, -0.1, 0])
        )
        for rule_index, rule in enumerate(rules, 1):
            self.play(Write(rule), run_time=0.7)
            self.teaching_pause(f"PW01_rule_{rule_index}")
        self.stop("PW01_definition")
        self.clean(keep=(self.header, self.heading))
        reason = ar("لماذا يجب أن تكون المصفوفة مربعة؟", 28).move_to([0, 1.65, 0])
        d1 = MathTex("m", r"\times", "n", font_size=48).move_to([-2.4, 0.3, 0])
        d2 = MathTex("m", r"\times", "n", font_size=48).move_to([2.4, 0.3, 0])
        names = VGroup(
            math("A", 34).next_to(d1, UP, buff=0.3),
            math("A", 34).next_to(d2, UP, buff=0.3),
        )
        times = math(r"\times", 38).move_to([0, 0.3, 0])
        self.show(reason, d1, d2, names, times)
        guides = VGroup(highlight(d1[2], ACCENT), highlight(d2[0], WARM))
        necessary = MathTex("n", "=", "m", font_size=44).move_to([0, -0.85, 0])
        self.play(
            Create(guides),
            TransformFromCopy(d1[2], necessary[0]),
            Write(necessary[1]),
            TransformFromCopy(d2[0], necessary[2]),
            run_time=0.8,
        )
        self.stop("PW02_inner_condition")
        self.play(
            FadeOut(guides),
            Transform(d1, MathTex("n", r"\times", "n", font_size=48).move_to(d1)),
            Transform(d2, MathTex("n", r"\times", "n", font_size=48).move_to(d2)),
            run_time=0.8,
        )
        conclusion = math(
            r"m=n\quad\Longrightarrow\quad A:\ n\times n", 40, COEFFICIENT
        ).move_to([0, -2.05, 0])
        self.show(conclusion)
        self.stop("PW02_square_reason")

    def example_four(self):
        self.clean(keep=(self.header,))
        self.example(4, "قوى المصفوفة")
        for power in (2, 3):
            if power == 3:
                self.clean(keep=(self.header, self.heading))
            A = matrix([[1, 2 * (power - 1)], [0, 1]], size=41, h_buff=0.6, v_buff=0.5)
            B = matrix([[1, 2], [0, 1]], size=41, h_buff=0.6, v_buff=0.5)
            C = matrix([[1, 2 * power], [0, 1]], size=41, h_buff=0.6, v_buff=0.5)
            C.entries.set_opacity(0)
            times, equals = math(r"\times", 40), math("=", 42)
            VGroup(A, times, B, equals, C).arrange(RIGHT, buff=0.65).move_to(
                [0, -0.05, 0]
            )
            labels = VGroup(
                math("A" if power == 2 else r"A^2", 33).next_to(A, UP, buff=0.28),
                math("A", 33).next_to(B, UP, buff=0.28),
                math(rf"A^{power}", 33).next_to(C, UP, buff=0.28),
            )
            relation = math(
                r"A^2=AA" if power == 2 else r"A^3=A^2A", 39, COEFFICIENT
            ).move_to([0, 1.65, 0])
            self.show(A, B, C, times, equals, labels, relation)
            self.stop(f"PW03_A{power}_setup")
            if power == 2:
                guides = None
                for i in range(2):
                    for j in range(2):
                        guides = self._product_cell_demo(
                            A,
                            B,
                            C,
                            i,
                            j,
                            guides=guides,
                            stage_prefix=f"PW03_A{power}",
                            calculation_panel=True,
                        )
                self.play(FadeOut(guides), run_time=0.3)
            else:
                # The complete A^2 calculation has established the method.
                # Reveal A^3 entries directly, without another arithmetic lesson.
                for i in range(2):
                    for j in range(2):
                        self.play(C.cell(i, j).animate.set_opacity(1), run_time=0.20)
                        self.teaching_pause(f"PW03_A3_entry_{i+1}{j+1}")
            self.stop(f"PW03_A{power}_result")
        self.clean(keep=(self.header, self.heading))
        matrices = VGroup(*[matrix([[1, 2 * k], [0, 1]], size=39) for k in (1, 2, 3)])
        matrices.arrange(RIGHT, buff=1.5).move_to([0, 0.4, 0])
        labels = VGroup(
            *[
                math("A" if k == 1 else rf"A^{k}", 34).next_to(m, UP, buff=0.3)
                for k, m in enumerate(matrices, 1)
            ]
        )
        for index, (M, label) in enumerate(zip(matrices, labels), 1):
            self.show(M, label)
            self.teaching_pause(f"PW03_pattern_matrix_{index}")
        guides = VGroup(*[highlight(m.cell(0, 1), COEFFICIENT) for m in matrices])
        factors = VGroup(
            *[
                math(rf"2\cdot{k}", 32, COEFFICIENT).next_to(m, DOWN, buff=0.35)
                for k, m in enumerate(matrices, 1)
            ]
        )
        self.play(
            Create(guides),
            *[TransformFromCopy(m.cell(0, 1), f) for m, f in zip(matrices, factors)],
            run_time=0.8,
        )
        note = ar("نلاحظ وجود نمط يعتمد على الأس", 26).move_to([0, -1.6, 0])
        pattern = math(
            r"A^n=\begin{bmatrix}1&2n\\0&1\end{bmatrix}", 43, COEFFICIENT
        ).move_to([0, -2.7, 0])
        self.show(note)
        self.play(Write(pattern), run_time=0.85)
        self.stop("PW03_example4_pattern")

    def power_identities(self):
        self.clean(keep=(self.header,))
        self.definition("خصائص إضافية لقوى المصفوفات")
        note = (
            ar("مفكوك المربع الكامل لمصفوفتين مربعتين من نفس النوع", 26)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.7)
        )
        product = MathTex(
            r"(A\pm B)^2",
            "=",
            "(",
            "A",
            r"\pm",
            "B",
            ")",
            "(",
            "A",
            r"\pm",
            "B",
            ")",
            font_size=40,
        ).move_to([0, 0.7, 0])
        expansion = MathTex(
            r"A^2", r"\pm", "AB", r"\pm", "BA", "+", r"B^2", font_size=40
        ).move_to([0, -0.45, 0])
        self.show(note, product)
        self.teaching_pause("PI01_square_product")
        for left, right, dest, sign in [
            (3, 8, 0, None),
            (3, 10, 2, 1),
            (5, 8, 4, 3),
            (5, 10, 6, 5),
        ]:
            guides = VGroup(
                highlight(product[left], WARM), highlight(product[right], ACCENT)
            )
            if sign is not None:
                self.play(Write(expansion[sign]), run_time=0.22)
            self.play(
                Create(guides),
                TransformFromCopy(
                    VGroup(product[left], product[right]), expansion[dest]
                ),
                run_time=0.6,
            )
            self.play(FadeOut(guides), run_time=0.2)
        self.stop("PI01_four_terms")
        condition = math("AB=BA", 38, ACCENT).move_to([0, -1.55, 0])
        shortened = math(r"(A\pm B)^2=A^2\pm2AB+B^2", 40).move_to([0, -2.6, 0])
        self.show(condition)
        self.teaching_pause("CONDITION_text", "definition")
        self.play(
            Indicate(expansion[2], color=ACCENT),
            Indicate(expansion[4], color=ACCENT),
            run_time=0.6,
        )
        self.play(TransformFromCopy(expansion, shortened), run_time=0.8)
        self.stop("PI01_square_expansion")
        self.clean(keep=(self.header, self.heading))
        note = (
            ar("بصورة عامة لا يمكن توزيع الأس على حاصل ضرب مصفوفتين", 26)
            .to_edge(RIGHT, buff=0.7)
            .set_y(1.65)
        )
        first = MathTex(r"(AB)^2", "=", "A", "B", "A", "B", font_size=40).move_to(
            [0, 0.5, 0]
        )
        second = MathTex(r"A^2B^2", "=", "A", "A", "B", "B", font_size=40).move_to(
            [0, -0.65, 0]
        )
        self.show(note, first, second)
        self.teaching_pause("PI02_power_comparison")
        guides = VGroup(highlight(first[3:5], WARM), highlight(second[3:5], WARM))
        general = math(r"(AB)^k\neq A^kB^k", 40, WARM).move_to([0, -2, 0])
        self.play(Create(guides), FadeIn(general), run_time=0.5)
        self.stop("PI02_order_matters")
        self.play(FadeOut(note), FadeOut(guides), FadeOut(general), run_time=0.3)
        condition = math("AB=BA", 40, ACCENT).move_to([0, 1.65, 0])
        self.show(condition)
        self.teaching_pause("CONDITION_text", "definition")
        self.teaching_pause("PI02_commuting_condition")
        commuting_note = (
            ar("بشرط تحقق التبادل", 26).to_edge(RIGHT, buff=0.7).set_y(1.65)
        )
        self.show(commuting_note)
        swapped = first.copy()
        self.play(TransformFromCopy(first, swapped), run_time=0.35)
        self.play(swapped.animate.move_to([0, -1.65, 0]), run_time=0.55)
        self.play(Swap(swapped[3], swapped[4], path_arc=PI / 2), run_time=1.0)
        conditional = math(r"AB=BA\Longrightarrow(AB)^k=A^kB^k", 40, ACCENT).move_to(
            [0, -2.8, 0]
        )
        self.show(conditional)
        self.stop("PI02_commuting_powers")
        self.clean(keep=(self.header, self.heading))
        special = (
            VGroup(
                math(r"(AI_n)^k=A^kI_n^k=A^k", 40),
                # Source qualification: the zero-matrix identity excludes k=0.
                math(r"(AO)^k=A^kO^k=O,\qquad k\ge1", 40),
            )
            .arrange(DOWN, buff=0.9)
            .move_to([0, 0, 0])
        )
        special[0].move_to([0, 0.7, 0])
        special[1].move_to([0, -1.4, 0])
        identity_note = (
            ar("الضرب في مصفوفة الوحدة", 26).to_edge(RIGHT, buff=0.7).set_y(1.65)
        )
        zero_note = (
            ar("الضرب في المصفوفة الصفرية", 26).to_edge(RIGHT, buff=0.7).set_y(-0.5)
        )
        self.show(identity_note, special[0])
        self.teaching_pause("PI02_identity_power")
        self.show(zero_note, special[1])
        self.stop("PI02_special_cases")
        self.clean(keep=(self.header, self.heading))
        note = self.definition_note(
            "قد يكون حاصل ضرب مصفوفتين مصفوفة صفرية رغم أن أياً منهما ليست مصفوفة صفرية.",
            size=26,
            max_width=11.8,
            max_height=0.95,
        )
        A = matrix([[1, 0], [0, 0]], size=40)
        B = matrix([[0, 0], [0, 1]], size=40)
        C = matrix([[0, 0], [0, 0]], size=40)
        times, eq = math(r"\times", 38), math("=", 40)
        VGroup(A, times, B, eq, C).arrange(RIGHT, buff=0.6).move_to([0, -0.15, 0])
        implication = math(
            r"AB=O\quad\nRightarrow\quad A=O\ \mathrm{or}\ B=O", 38, WARM
        ).move_to([0, -2.1, 0])
        self.show(note)
        self.teaching_pause("PI03_zero_product_statement")
        self.show(A, B, times)
        self.teaching_pause("PI03_zero_product_operands")
        self.play(
            Create(highlight(A.cell(0, 0), COEFFICIENT)),
            Create(highlight(B.cell(1, 1), COEFFICIENT)),
            run_time=0.5,
        )
        self.show(eq, C, implication)
        self.stop("PI03_zero_product")

    def exercises(self):
        self.clean(keep=(self.header,))

        # Match Lecture 1-1 exercise mode: temporarily hide header.
        if self.header is not None and self.header in self.mobjects:
            self.play(
                self.header.animate.shift(UP * 0.42).set_opacity(0),
                run_time=0.35,
            )

        intro = ar(
            "تمارين متنوعة",
            46,
            WHITE,
            WEIGHT_BOLD,
        ).move_to([0, 0.20, 0])
        self.play(FadeIn(intro), run_time=0.35)

        heading_target = ar(
            "تمارين متنوعة",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        heading_target.to_edge(RIGHT, buff=0.60).set_y(3.12)

        self.play(
            Transform(intro, heading_target),
            run_time=0.55,
        )
        self.heading = intro
        self.stop("EX00_section")

        # --------------------------------------------------------
        # Exercise 1
        # --------------------------------------------------------
        ex1_heading = ar(
            "تمرين 1",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex1_heading.to_edge(RIGHT, buff=0.60).set_y(3.12)
        self.play(
            ReplacementTransform(self.heading, ex1_heading),
            run_time=0.35,
        )
        self.heading = ex1_heading

        q1_label = ar(
            "المطلوب: أوجد قيمة المتغير التي تحقق كل معادلة",
            24,
            WHITE,
            WEIGHT_REGULAR,
        )
        q1_label.to_edge(RIGHT, buff=0.62).set_y(2.58)

        q1a = math(
            r"\begin{bmatrix}k&1\end{bmatrix}"
            r"\begin{bmatrix}1&2\\3&4\end{bmatrix}"
            r"\begin{bmatrix}k\\1\end{bmatrix}=4",
            32,
            WHITE,
        ).move_to([0, 1.00, 0])

        q1b = math(
            r"\begin{bmatrix}k&1&1\end{bmatrix}"
            r"\begin{bmatrix}"
            r"1&1&0\\"
            r"1&0&2\\"
            r"0&2&-3"
            r"\end{bmatrix}"
            r"\begin{bmatrix}k\\1\\1\end{bmatrix}=0",
            29,
            WHITE,
        ).move_to([0, -0.80, 0])
        self._fit_width(q1b, 12.3)

        self.show(q1_label, q1a)
        self.teaching_pause("EX01_equation_1", "board solution")
        self.show(q1b)
        self.stop("EX01_overview")

        self.play(FadeOut(q1b), run_time=0.25)
        q1a_top = q1a.copy().scale(0.92).to_edge(LEFT, buff=0.62).set_y(1.78)
        self.play(Transform(q1a, q1a_top), run_time=0.32)
        self.stop("EX01_part1", "board solution")

        self.play(FadeOut(q1a), run_time=0.25)
        q1b_top = q1b.copy().scale(0.92).to_edge(LEFT, buff=0.62).set_y(1.65)
        self.play(FadeIn(q1b_top), run_time=0.32)
        self.stop("EX01_part2", "board solution")

        self.play(
            FadeOut(q1b_top),
            FadeOut(q1_label),
            run_time=0.26,
        )

        # --------------------------------------------------------
        # Exercise 2
        # --------------------------------------------------------
        ex2_heading = ar(
            "تمرين 2",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex2_heading.to_edge(RIGHT, buff=0.60).set_y(3.12)
        self.play(
            ReplacementTransform(self.heading, ex2_heading),
            run_time=0.35,
        )
        self.heading = ex2_heading

        ex2_line1 = math(r"A:\ n\times(n+2),\qquad B:\ m\times(6-m)", 28)
        ex2_line2 = math(
            r"AB,BA\ \mathrm{defined}\quad\Longrightarrow\quad m,n\ ?", 28, COEFFICIENT
        )
        ex2_data = VGroup(ex2_line1, ex2_line2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.30
        )
        self._fit_width(ex2_data, 11.8)
        ex2_data.to_edge(LEFT, buff=0.62).set_y(2.60)
        ex2_ar, ex2_vars = VGroup(), VGroup()

        self.show(ex2_ar, ex2_vars, ex2_data)
        self.stop("EX02_question", "board solution")

        self.play(
            FadeOut(ex2_ar),
            FadeOut(ex2_vars),
            FadeOut(ex2_data),
            run_time=0.26,
        )

        # --------------------------------------------------------
        # Exercise 3
        # --------------------------------------------------------
        ex3_heading = ar(
            "تمرين 3",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex3_heading.to_edge(RIGHT, buff=0.60).set_y(3.12)
        self.play(
            ReplacementTransform(self.heading, ex3_heading),
            run_time=0.35,
        )
        self.heading = ex3_heading

        A3 = math(
            r"A=\begin{bmatrix}\frac12&\frac12\\\frac12&\frac12\end{bmatrix}",
            28,
            WHITE,
        ).move_to([-3.70, 1.20, 0])
        B3 = math(
            r"B=\begin{bmatrix}1&0\\0&-1\end{bmatrix}",
            28,
            WHITE,
        ).move_to([0, 1.20, 0])
        C3 = math(
            r"C=AB",
            28,
            WHITE,
        ).move_to([3.50, 1.20, 0])

        find3_ar = VGroup()

        find3 = math(
            r"A^{37},\quad B^{63},\quad B^{138},\quad C^{42}\ ?",
            28,
            COEFFICIENT,
        ).move_to([0, -0.75, 0])

        VGroup(A3, B3, C3).arrange(RIGHT, buff=0.65).to_edge(LEFT, buff=0.62).set_y(
            2.65
        )
        find3.to_edge(LEFT, buff=0.62).set_y(1.85)
        self.show(A3, B3, C3, find3_ar)
        # Same four requests, independently revealed for board work.
        requests = VGroup(*[math(tex, 28, COEFFICIENT) for tex in
            (r"A^{37}", r"B^{63}", r"B^{138}", r"C^{42}\ ?")]).arrange(RIGHT, buff=.42)
        requests.to_edge(LEFT, buff=.62).set_y(1.85)
        for part, request in enumerate(requests, 1):
            self.show(request)
            self.teaching_pause(f"EX03_part_{part}", "board solution")
        self.add(requests)
        find3 = requests
        self.stop("EX03_question", "board solution")

        self.play(
            FadeOut(VGroup(A3, B3, C3, find3_ar, find3)),
            run_time=0.27,
        )

        # --------------------------------------------------------
        # Exercise 4
        # --------------------------------------------------------
        ex4_heading = ar(
            "تمرين 4",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex4_heading.to_edge(RIGHT, buff=0.60).set_y(3.12)
        self.play(
            ReplacementTransform(self.heading, ex4_heading),
            run_time=0.35,
        )
        self.heading = ex4_heading

        A4 = math(
            r"A=\begin{bmatrix}" r"\sin x&\cos x\\" r"\cos x&\sin x" r"\end{bmatrix}",
            28,
            WHITE,
        ).move_to([-3.20, 0.78, 0])

        B4 = math(
            r"B=\begin{bmatrix}" r"0&\sin(2x)\\" r"\sin(2x)&0" r"\end{bmatrix}",
            28,
            WHITE,
        ).move_to([2.65, 0.78, 0])

        find4 = math(
            r"A^2-B\ ?",
            28,
            COEFFICIENT,
        ).move_to([0, -1.15, 0])

        VGroup(A4, B4).arrange(RIGHT, buff=0.70).to_edge(LEFT, buff=0.62).set_y(2.65)
        find4.to_edge(LEFT, buff=0.62).set_y(1.85)
        find4_ar = VGroup()
        self.show(A4, B4, find4, find4_ar)
        self.stop("EX04_question", "board solution")

        self.play(
            FadeOut(VGroup(A4, B4, find4, find4_ar)),
            run_time=0.27,
        )

        # --------------------------------------------------------
        # Exercise 5
        # --------------------------------------------------------
        ex5_heading = ar(
            "تمرين 5",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex5_heading.to_edge(RIGHT, buff=0.60).set_y(3.12)
        self.play(
            ReplacementTransform(self.heading, ex5_heading),
            run_time=0.35,
        )
        self.heading = ex5_heading

        A5 = math(
            r"A=\begin{bmatrix}1&\frac13\\c&d\end{bmatrix}",
            30,
            WHITE,
        ).move_to([0, 0.75, 0])

        find5 = math(r"c,d\ ?\qquad A^2=-I", 28, COEFFICIENT)
        A5.to_edge(LEFT, buff=0.62).set_y(2.65)
        find5.to_edge(LEFT, buff=0.62).set_y(1.85)
        find5_ar = VGroup()

        self.show(A5, find5, find5_ar)
        self.stop("EX05_question", "board solution")

    # ============================================================
    # Q — THEORETICAL TEST
    # ============================================================
    def theoretical_test(self):
        self.clean(keep=(self.header,))

        if self.header is not None and self.header in self.mobjects:
            self.play(
                self.header.animate.shift(DOWN * 0.42).set_opacity(1),
                run_time=0.35,
            )

        self.theory()

        # --------------------------------------------------------
        # Question 1
        # --------------------------------------------------------
        q1_first = self._rtl_mix(
            math("AB=BA", 37, COEFFICIENT),
            ar("إذا كان", 27, WHITE, WEIGHT_BOLD),
            math(r"A_{m\times n},\ B_{p\times q}", 34),
            ar("للمصفوفتين", 27, WHITE, WEIGHT_BOLD),
            y=1.72,
            buff=0.15,
            max_width=12.4,
        )
        q1_last = self._rtl_mix(
            ar("؟", 28, WHITE, WEIGHT_BOLD),
            math("A,B", 34),
            ar("فما الشرط اللازم على أبعاد المصفوفتين", 27, WHITE, WEIGHT_BOLD),
            y=1.00,
            buff=0.15,
            max_width=12.4,
        )
        q1 = VGroup(q1_first, q1_last)

        self.show(q1)
        self.teaching_pause("T01_prompt", "student attempt")
        self._countdown(center=(0, -1.45, 0))

        ans1 = math(
            r"m=n=p=q",
            42,
            ACCENT,
        )
        self._answer_box(ans1, y=-0.10)
        self.stop("T01_question", "student attempt")

        # --------------------------------------------------------
        # Question 2
        # --------------------------------------------------------
        self.clean(keep=(self.header, self.heading))
        self.theory()

        q2_line1 = self._rtl_mix(
            math(r"AB=A,\quad BA=B", 35),
            ar("مصفوفة مربعة، بحيث", 27, WHITE, WEIGHT_BOLD),
            math("A,B", 34),
            ar("إذا كانت كل من", 27, WHITE, WEIGHT_BOLD),
            y=1.72,
            buff=0.15,
            max_width=12.4,
        )
        q2_line2 = self._rtl_mix(
            ar("؟", 28, WHITE, WEIGHT_BOLD),
            ar("تساوي", 27, WHITE, WEIGHT_BOLD),
            math(r"A^2,\ B^2", 36, COEFFICIENT),
            ar("فإن", 27, WHITE, WEIGHT_BOLD),
            y=1.00,
            buff=0.15,
            max_width=12.4,
        )

        self.show(q2_line1, q2_line2)
        self.teaching_pause("T02_prompt", "student attempt")
        self._countdown(center=(0, -1.45, 0))

        ans2 = math(
            r"A^2=A,\qquad B^2=B",
            39,
            ACCENT,
        )
        self._answer_box(ans2, y=-0.12)
        self.stop("T02_question", "student attempt")

        # --------------------------------------------------------
        # Question 3
        # --------------------------------------------------------
        self.clean(keep=(self.header, self.heading))
        self.theory()

        q3 = self._rtl_mix(
            ar("؟", 28, WHITE, WEIGHT_BOLD),
            ar("تساوي", 27, WHITE, WEIGHT_BOLD),
            math(r"(A-I)^2", 39, COEFFICIENT),
            ar("فإن", 27, WHITE, WEIGHT_BOLD),
            math(r"A^2=A", 38, WHITE),
            ar("مصفوفة تحقق", 27, WHITE, WEIGHT_BOLD),
            math("A", 36, WHITE),
            ar("إذا كانت", 27, WHITE, WEIGHT_BOLD),
            y=1.38,
            buff=0.12,
            max_width=12.5,
        )

        self.show(q3)
        self.teaching_pause("T03_prompt", "student attempt")
        self._countdown(center=(0, -1.45, 0))

        ans3 = math(
            r"(A-I)^2=I-A",
            41,
            ACCENT,
        )
        self._answer_box(ans3, y=-0.10)
        self.stop("T03_question", "student attempt")

    # ============================================================
    # R — HOMEWORK
    # ============================================================
    def homework_section(self):
        self.clean(keep=(self.header, self.heading))
        self.homework(1)

        prompt1 = ar(
            "إذا كان حاصل الضرب التالي، فأوجد قيم المتغيرات",
            26,
            WHITE,
            WEIGHT_REGULAR,
        )
        prompt1.to_edge(RIGHT, buff=0.68)
        prompt1.next_to(
            self.heading,
            DOWN,
            buff=0.34,
            aligned_edge=RIGHT,
        )

        vars1 = math(
            r"x,\ y,\ z",
            34,
            COEFFICIENT,
        ).next_to(prompt1, LEFT, buff=0.18)

        hw1 = math(
            r"\begin{bmatrix}"
            r"4&1&2\\"
            r"0&5&3"
            r"\end{bmatrix}"
            r"\begin{bmatrix}"
            r"3&4&5\\"
            r"-1&0&-2\\"
            r"3&4&7"
            r"\end{bmatrix}"
            r"="
            r"\begin{bmatrix}"
            r"8x+3y&6z&32\\"
            r"4&12&26x-5y"
            r"\end{bmatrix}",
            31,
            WHITE,
        )
        self._fit_width(hw1, 12.2)
        hw1.move_to([0, -0.25, 0])

        self.show(prompt1, vars1, hw1)
        self.stop("H01_question", "homework")

        # --------------------------------------------------------

        self.clean(keep=(self.header,self.heading))
        self.homework(2)
        dims=math(r'A:(10-m)\times(n+2),\quad B:(m+4)\times n',31)
        ask=math(r'AB,BA\ \mathrm{defined}\quad;\quad m,n=?',31,COEFFICIENT)
        block=VGroup(dims,ask).arrange(DOWN,buff=.4).move_to([0,.1,0])
        self.show(block);self.stop('H02_dimensions','homework')

        # Homework 3 — power patterns
        # --------------------------------------------------------
        self.clean(keep=(self.header, self.heading))
        self.homework(3)

        prompt2 = self._rtl_mix(
            ar("لكل من", 27, WHITE, WEIGHT_REGULAR),
            math(r"A^k", 36, COEFFICIENT),
            ar("أوجد", 27, WHITE, WEIGHT_REGULAR),
            y=1.85,
        ).to_edge(RIGHT, buff=0.68)

        hw2a = math(
            r"1)\qquad A=\begin{bmatrix}3&-4\\1&-1\end{bmatrix}",
            39,
            WHITE,
        ).move_to([-3.10, 0.55, 0])

        hw2b = math(
            r"2)\qquad A=\begin{bmatrix}\cos x&-\sin x\\\sin x&\cos x\end{bmatrix}",
            39,
            WHITE,
        ).move_to([3.05, 0.55, 0])

        VGroup(hw2a, hw2b).arrange(RIGHT, buff=1.05).move_to([0, 0.30, 0])
        self.show(prompt2, hw2a, hw2b)
        self.stop("H03_parts12", "homework")
        # Existing two matrices remain; the third part is added on the same page.
        pair=VGroup(hw2a,hw2b)
        self.play(pair.animate.scale(.82).move_to([0,.65,0]),run_time=.35)
        hw3c=math(r"3)\qquad A=\begin{bmatrix}1&1\\2&2\end{bmatrix}",34).move_to([0,-1.25,0])
        self.show(hw3c);self.stop("H03_question", "homework")
        self.clean(keep=(self.header,self.heading))
        self.homework(4)
        data=math(r"A=\begin{bmatrix}1&3\\0&1\end{bmatrix}",34)
        ask=math(r"A^{102}-3A^{28}+A+I=?",32,COEFFICIENT)
        row=VGroup(data,math(';',30),ask).arrange(RIGHT,buff=.55).move_to([0,.1,0])
        self._fit_width(row,11.8);self.show(row);self.stop("H04_question", "homework")



    def matrix_equation_application(self):
        matrix_equation_application(self)

    def product_equation_application(self):
        product_equation_application(self)
