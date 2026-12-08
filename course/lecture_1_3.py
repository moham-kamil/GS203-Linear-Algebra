"""Lecture 1-3 — Transpose, Trace and Matrix Polynomials.
Scientific source: Lecture 1-3(1).docx. Lecture Framework v1.2.
Render: manim -ql lecture_1_3.py TransposeTraceLecture
Set LECTURE_QA_DIR to capture named teaching states.
Set LECTURE_SECTION to render one method for review.
"""

from logical_applications import transpose_application, trace_application
import os

import numpy as np
from lecture_framework import (
    ACCENT,
    COEFFICIENT,
    MUTED,
    VARIABLE,
    WARM,
    WEIGHT_BOLD,
    CourseLecture,
    ar,
    highlight,
    math,
    matrix,
    uniform_col_box,
    uniform_row_box,
)

from manim import *


class TransposeTraceLecture(CourseLecture):
    CHAPTER_AR = "الباب الأول — المصفوفات وجبر المصفوفات"
    LECTURE_AR = "المحاضرة \u200e1-3\u200e"
    LECTURE_EN = "Lecture 1-3"
    TITLE_AR = "محورة وأثر المصفوفة"
    TITLE_EN = "Transpose and Trace"

    def construct(self):
        sections = [
            ("Intro", "formal_intro"),
            ("Transpose", "transpose_definition"),
            ("Example 1", "example_one"),
            ("Transpose properties", "transpose_properties"),
            ("Application 1", "transpose_application"),
            ("Trace", "trace_definition"),
            ("Example 2", "example_two"),
            ("Trace properties", "trace_properties"),
            ("Application 2", "trace_application"),
            ("Polynomials", "polynomial_definition"),
            ("Example 3", "example_three"),
            ("Polynomial properties", "polynomial_properties"),
            ("Exercises", "exercises"),
            ("Homework", "homework_section"),
        ]
        selected = os.getenv("LECTURE_SECTION")
        if selected and selected != "formal_intro":
            self.header = self.header_template()
            self.add(self.header)
        for label, method in sections:
            if selected and selected != method:
                continue
            self.next_section(label)
            getattr(self, method)()

    def new_slide(self, title, related=False):
        retained = (self.header, self.heading) if related else (self.header,)
        self.clean(keep=tuple(x for x in retained if x is not None))
        self.definition(title)

    def example_start(self, number, title):
        self.clean(keep=tuple(x for x in (self.header, self.heading) if x is not None))
        self.example(number, title)

    def property_page(self, text, tex, size=38):
        # The blue section heading stays on screen between every property.
        self.clean(keep=(self.header, self.heading))
        subtitle = self.fit_width(ar(text, 26, WHITE, WEIGHT_BOLD), 12)
        subtitle.to_edge(RIGHT, buff=0.68).set_y(1.73)
        equation = self.formula(tex, 0.80, size, WHITE)
        panel = self.calculation_panel(
            equation, min_width=max(4, equation.width + 0.6), color=WHITE
        )
        self.property_box = VGroup(panel, equation)
        self.show(subtitle, self.property_box)
        self.property_slide_number = getattr(self, "property_slide_number", 0) + 1
        self.teaching_pause(f"PROPERTY_{self.property_slide_number:02d}_formula")
        return subtitle, equation, panel

    def rotating_transpose(self, source, target, label, stage):
        # A half-turn about the in-plane anti-diagonal exchanges rows/columns.
        # Restore upright glyphs at the destination; retain the source matrix.
        flying = source.copy().move_to(target)
        self.play(TransformFromCopy(source, flying), run_time=0.55)
        self.play(
            Rotate(
                flying,
                angle=PI,
                axis=np.array([1.0, -1.0, 0.0]),
                about_point=flying.get_center(),
            ),
            run_time=0.85,
        )
        self.play(ReplacementTransform(flying, target), run_time=0.35)
        self.show(label, time=0.25)
        self.stop(stage)

    def formula(self, tex, y=0, size=40, color=WHITE):
        return self.fit_width(math(tex, size, color), 12).move_to([0, y, 0])

    def two_sides(self, left, right, prefix, rotations=None, size=32):
        """Build two centered calculation chains and compare their final values.

        Each stage is a list of separately addressable TeX tokens. Rotation
        mappings identify only matrix tokens, leaving operators upright.
        """
        rotations = rotations or {}
        results = []
        rows = []
        for side, stages, y in [("left", left, -0.55), ("right", right, -2.25)]:
            parts = [MathTex(*tokens, font_size=size) for tokens in stages]
            row = VGroup(*parts).arrange(RIGHT, buff=0.09)
            self.fit_width(row, 11.9).move_to([0, y, 0])
            rows.append(row)
            self.play(TransformFromCopy(self.property_box[1], parts[0]), run_time=0.55)
            self.teaching_pause(f"{prefix}_{side}_operands")
            for index in range(1, len(parts)):
                turns = rotations.get((side, index), [])
                targets = {destination for _, _, destination in turns}
                ordinary = VGroup(
                    *[part for j, part in enumerate(parts[index]) if j not in targets]
                )
                if ordinary.submobjects:
                    self.show(ordinary, time=0.3)
                for source_stage, source_token, destination in turns:
                    source = parts[source_stage][source_token]
                    target = parts[index][destination]
                    flying = source.copy().move_to(target)
                    self.play(TransformFromCopy(source, flying), run_time=0.4)
                    self.play(
                        Rotate(
                            flying,
                            PI,
                            axis=np.array([1.0, -1.0, 0.0]),
                            about_point=flying.get_center(),
                        ),
                        run_time=0.7,
                    )
                    self.play(ReplacementTransform(flying, target), run_time=0.3)
                self.stop(f"{prefix}_{side}_step_{index}")
            results.append(parts[-1][-1])
        boxes = VGroup(*[highlight(result, COEFFICIENT, 0.10) for result in results])
        self.play(
            Create(boxes),
            *[result.animate.set_color(COEFFICIENT) for result in results],
            run_time=0.45,
        )
        self.stop(f"{prefix}_equal_results")
        return VGroup(*rows, boxes)

    def transpose_entries(self, A, AT, prefix):
        """Copy each row into its destination column without rotating glyphs."""
        AT.entries.set_opacity(0)
        self.show(AT)
        guides = None
        for i in range(A.nrows):
            new = VGroup(uniform_row_box(A, i, WARM), uniform_col_box(AT, i, ACCENT))
            if guides is None:
                guides = new
                self.play(Create(guides), run_time=0.35)
            else:
                self.play(Transform(guides, new), run_time=0.45)
            for j in range(A.ncols):
                pair = VGroup(
                    highlight(A.cell(i, j), COEFFICIENT, 0.05),
                    highlight(AT.cell(j, i), COEFFICIENT, 0.05),
                )
                self.play(Create(pair), run_time=0.15)
                self.land_value(A.cell(i, j), AT.cell(j, i), run_time=0.4)
                self.play(FadeOut(pair), run_time=0.15)
            self.stop(f"{prefix}_row_{i+1}_to_column")
        self.play(FadeOut(guides), run_time=0.25)

    def transpose_definition(self):
        self.new_slide("محورة المصفوفة")
        note = self.definition_note(
            "محورة أو منقولة المصفوفة هي عملية يتم فيها تبديل الصفوف بالأعمدة والأعمدة بالصفوف مع المحافظة على ترتيب العناصر.",
            size=26,
            max_width=11.8,
            max_height=0.85,
        )
        self.show(note)
        self.teaching_pause("TRANSPOSE_definition_text")
        A = matrix(
            [
                [r"a_{11}", r"a_{12}", r"\cdots", r"a_{1n}"],
                [r"a_{21}", r"a_{22}", r"\cdots", r"a_{2n}"],
                [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{m1}", r"a_{m2}", r"\cdots", r"a_{mn}"],
            ],
            x=-3.2,
            y=-0.25,
            size=28,
            h_buff=0.3,
            v_buff=0.3,
        )
        AT = matrix(
            [
                [r"a_{11}", r"a_{21}", r"\cdots", r"a_{m1}"],
                [r"a_{12}", r"a_{22}", r"\cdots", r"a_{m2}"],
                [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{1n}", r"a_{2n}", r"\cdots", r"a_{mn}"],
            ],
            x=3.2,
            y=-0.25,
            size=28,
            h_buff=0.3,
            v_buff=0.3,
        )
        names = VGroup(
            math("A=", 30).next_to(A, LEFT, buff=0.18),
            math("A^T=", 30).next_to(AT, LEFT, buff=0.18),
        )
        self.show(A, names)
        self.teaching_pause("T01_source_matrix")
        self.transpose_entries(A, AT, "T01_general")
        dims = VGroup(
            math(r"\boldsymbol{m\times n}", 36).next_to(A, DOWN, buff=0.28),
            math(r"\boldsymbol{n\times m}", 36).next_to(AT, DOWN, buff=0.28),
        )
        self.show(dims)
        self.stop("T01_dimensions")
        summary = self.formula(
            r"A_{m\times n}\ \longrightarrow\ A^T_{n\times m}", -2.55, 34, ACCENT
        )
        notation = self.formula(
            r"A^T=A^{\prime},\qquad a_{ij}\longrightarrow a_{ji}", -3.25, 32
        )
        self.show(summary, notation)
        self.stop("T01_definition")

    def example_one(self):
        self.example_start(1, "محورة المصفوفة")
        A = matrix([[1, -2, 3], [4, 0, 5]], x=-3, y=0.3, size=40)
        AT = matrix([[1, 4], [-2, 0], [3, 5]], x=3, y=0.3, size=40)
        la = math("A=", 38).next_to(A, LEFT, buff=0.2)
        lt = math("A^T=", 38).next_to(AT, LEFT, buff=0.2)
        self.show(A, la, lt)
        self.stop("E01_given", "question")
        self.transpose_entries(A, AT, "E01")
        dims = self.formula(
            r"A_{2\times3}\quad\Longrightarrow\quad A^T_{3\times2}", -2.1, 36, ACCENT
        )
        self.show(dims)
        self.stop("E01_result")

    def transpose_properties(self):
        self.new_slide("خصائص محورة المصفوفة", related=True)
        self.property_page("محورة محورة المصفوفة تساوي المصفوفة نفسها", r"(A^T)^T=A")
        values = [[1, -2, 3], [4, 0, 5]]
        A = matrix(values, size=32, h_buff=0.4, v_buff=0.35)
        AT = matrix([[1, 4], [-2, 0], [3, 5]], size=32, h_buff=0.4, v_buff=0.35)
        AA = matrix(values, size=32, h_buff=0.4, v_buff=0.35)
        VGroup(A, AT, AA).arrange(RIGHT, buff=1.25).move_to([0, -1.05, 0])
        labels = [
            math(t, 30).next_to(M, DOWN, buff=0.28)
            for t, M in zip(["A", "A^T", "(A^T)^T"], [A, AT, AA])
        ]
        self.show(A, labels[0])
        self.rotating_transpose(A, AT, labels[1], "TP01_first_rotation")
        self.rotating_transpose(AT, AA, labels[2], "TP01_involution")

        self.property_page("محورة الجمع والطرح", r"(A\pm B)^T=A^T\pm B^T")
        a = r"\begin{bmatrix}1&2\\3&4\end{bmatrix}"
        b = r"\begin{bmatrix}5&6\\7&8\end{bmatrix}"
        total = r"\begin{bmatrix}6&8\\10&12\end{bmatrix}"
        at = r"\begin{bmatrix}1&3\\2&4\end{bmatrix}"
        bt = r"\begin{bmatrix}5&7\\6&8\end{bmatrix}"
        result = r"\begin{bmatrix}6&10\\8&12\end{bmatrix}"
        self.two_sides(
            [
                [r"(A+B)^T=", r"\left(", a, "+", b, r"\right)^T"],
                ["=", r"\left(", total, r"\right)^T"],
                ["=", result],
            ],
            [
                [
                    r"A^T+B^T=",
                    r"\left(",
                    a,
                    r"\right)^T",
                    "+",
                    r"\left(",
                    b,
                    r"\right)^T",
                ],
                ["=", at, "+", bt],
                ["=", result],
            ],
            "TP02_sum",
            {("left", 2): [(1, 2, 1)], ("right", 1): [(0, 2, 1), (0, 6, 3)]},
            size=30,
        )

        product_subtitle, _, _ = self.property_page(
            "محورة حاصل الضرب تعكس ترتيب العوامل", r"(AB)^T=B^TA^T"
        )
        a = r"\begin{bmatrix}1&2\\0&1\end{bmatrix}"
        b = r"\begin{bmatrix}2&0\\3&1\end{bmatrix}"
        ab = r"\begin{bmatrix}8&2\\3&1\end{bmatrix}"
        at = r"\begin{bmatrix}1&0\\2&1\end{bmatrix}"
        bt = r"\begin{bmatrix}2&3\\0&1\end{bmatrix}"
        result = r"\begin{bmatrix}8&3\\2&1\end{bmatrix}"
        example = self.two_sides(
            [
                [r"(AB)^T=", r"\left(", a, b, r"\right)^T"],
                ["=", r"\left(", ab, r"\right)^T"],
                ["=", result],
            ],
            [
                [r"B^TA^T=", r"\left(", b, r"\right)^T", r"\left(", a, r"\right)^T"],
                ["=", bt, at],
                ["=", result],
            ],
            "TP03_product",
            {("left", 2): [(1, 2, 1)], ("right", 1): [(0, 2, 1), (0, 5, 2)]},
            size=30,
        )
        self.clean(
            keep=(self.header, self.heading, product_subtitle, self.property_box)
        )
        equation = self.property_box
        source = MathTex("A", "B", font_size=43).move_to([0, -0.35, 0])
        source[0].set_color(WARM)
        source[1].set_color(ACCENT)
        self.show(source)
        lower = source.copy().shift(DOWN * 1.35)
        self.play(TransformFromCopy(source, lower), run_time=0.5)
        self.play(Swap(lower[0], lower[1]), run_time=0.6)
        target = MathTex("B^T", "A^T", font_size=43).move_to(lower)
        target[0].set_color(ACCENT)
        target[1].set_color(WARM)
        self.play(ReplacementTransform(lower, target), run_time=0.4)
        self.stop("TP03_reverse_product")
        special = VGroup(equation, source, target)
        self.play(special.animate.scale(0.76).shift(LEFT * 3.3), run_time=0.7)
        divider = Line(
            [0, 1.25, 0], [0, -3.1, 0], color=MUTED, stroke_width=1, stroke_opacity=0.35
        )
        self.play(Create(divider), run_time=0.3)
        chain = math(r"(A_1A_2\cdots A_n)^T=A_n^T\cdots A_2^TA_1^T", 24, WHITE).move_to(
            [3.3, 0.80, 0]
        )
        self.fit_width(chain, 5.75)
        panel = self.calculation_panel(chain, min_width=chain.width + 0.45, color=WHITE)
        self.show(panel, chain)
        original = MathTex("A_1", "A_2", r"\cdots", "A_n", font_size=34).move_to(
            [3.3, -0.4, 0]
        )
        self.show(original)
        copy = original.copy().shift(DOWN * 1.3)
        self.play(TransformFromCopy(original, copy), run_time=0.5)
        flipped = MathTex("A_n^T", r"\cdots", "A_2^T", "A_1^T", font_size=34).move_to(
            copy
        )
        self.play(*[Transform(copy[i], flipped[3 - i]) for i in range(4)], run_time=0.8)
        self.stop("TP04_special_and_general")

        self.property_page(
            "محورة الضرب في عدد ثابت", r"(kA)^T=kA^T,\qquad k\in\mathbb R"
        )
        a = r"\begin{bmatrix}1&2\\0&4\end{bmatrix}"
        triple = r"\begin{bmatrix}3&6\\0&12\end{bmatrix}"
        at = r"\begin{bmatrix}1&0\\2&4\end{bmatrix}"
        result = r"\begin{bmatrix}3&0\\6&12\end{bmatrix}"
        self.two_sides(
            [
                [r"(3A)^T=", r"\left(3", a, r"\right)^T"],
                ["=", r"\left(", triple, r"\right)^T"],
                ["=", result],
            ],
            [[r"3A^T=", r"3\left(", a, r"\right)^T"], ["=3", at], ["=", result]],
            "TP05_scalar",
            {("left", 2): [(1, 2, 1)], ("right", 1): [(0, 2, 1)]},
        )

        self.property_page(
            "محورة قوى المصفوفة", r"(A^k)^T=(A^T)^k,\qquad A:\ n\times n", 36
        )
        first = MathTex(r"(A^2)^T", "=", r"(AA)^T", font_size=38).move_to([0, -0.35, 0])
        self.show(first[0])
        self.show(first[1], time=0.2)
        self.play(TransformFromCopy(first[0], first[2]), run_time=0.55)
        self.teaching_pause("TP06_power_as_product")
        second = MathTex(r"A^T", r"A^T", "=", r"(A^T)^2", font_size=38).move_to(
            [0, -1.7, 0]
        )
        self.play(TransformFromCopy(first[2], second[0]), run_time=0.4)
        self.show(second[1], time=0.3)
        self.show(second[2], time=0.2)
        self.play(TransformFromCopy(second[:2], second[3]), run_time=0.55)
        self.stop("TP06_powers")

        self.property_page("محورة مصفوفة الوحدة", r"I_n^T=I_n")
        I = matrix(
            [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
            x=-2.3,
            y=-1.1,
            size=32,
            h_buff=0.35,
            v_buff=0.3,
        )
        IT = I.copy().move_to([2.3, -1.1, 0])
        label = math("I^T=I", 30).next_to(IT, DOWN, buff=0.25)
        self.show(I)
        self.rotating_transpose(I, IT, label, "TP07_identity")

    def trace_definition(self):
        self.new_slide("أثر المصفوفة")
        note = self.definition_note(
            "أثر المصفوفة المربعة هو مجموع عناصر القطر الرئيسي للمصفوفة.",
            size=27,
            max_width=11.8,
            max_height=0.6,
        )
        self.show(note)
        self.teaching_pause("TRACE_definition_text")
        A = matrix(
            [
                [r"a_{11}", r"a_{12}", r"\cdots", r"a_{1n}"],
                [r"a_{21}", r"a_{22}", r"\cdots", r"a_{2n}"],
                [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{n1}", r"a_{n2}", r"\cdots", r"a_{nn}"],
            ],
            y=-0.2,
            size=32,
            h_buff=0.45,
            v_buff=0.32,
        )
        self.show(A)
        expanded = MathTex(
            r"\operatorname{tr}(A)",
            "=",
            r"a_{11}",
            "+",
            r"a_{22}",
            "+",
            r"\cdots",
            "+",
            r"a_{nn}",
            font_size=36,
        ).move_to([0, -2.3, 0])
        self.show(expanded[:2])
        for i, index in enumerate([2, 4, 6, 8]):
            guide = highlight(A.cell(i, i), COEFFICIENT, 0.06)
            self.play(Create(guide), run_time=0.2)
            if i:
                self.play(Write(expanded[index - 1]), run_time=0.18)
            self.play(
                TransformFromCopy(A.cell(i, i), expanded[index].set_color(COEFFICIENT)),
                run_time=0.6,
            )
            self.stop(f"TR01_diagonal_{i+1}")
            self.play(FadeOut(guide), run_time=0.15)
        total = self.formula(
            r"\operatorname{tr}(A)=\sum_{i=1}^{n}a_{ii}", -3.15, 35, ACCENT
        )
        self.play(TransformFromCopy(expanded, total), run_time=0.55)
        self.stop("TR01_definition")
        self.teaching_loop(VGroup(*[A.cell(i, i) for i in range(4)]), "TR01_main_diagonal", COEFFICIENT)

    def example_two(self):
        self.example_start(2, "أثر المصفوفة")
        A = matrix([[3, 2, -1], [0, -4, 5], [7, 1, 2]], y=0.1, size=42)
        label = math("A=", 38).next_to(A, LEFT, buff=0.22)
        self.show(A, label)
        self.stop("E02_given", "question")
        calc = MathTex(
            r"\operatorname{tr}(A)",
            "=",
            "3",
            "+",
            "(-4)",
            "+",
            "2",
            "=",
            "1",
            font_size=35,
        ).move_to([0, -2.1, 0])
        box = self.calculation_panel(calc, min_width=7)
        self.play(FadeIn(box), Write(calc[:2]), run_time=0.35)
        for i, index in enumerate([2, 4, 6]):
            guide = highlight(A.cell(i, i), COEFFICIENT, 0.07)
            self.play(Create(guide), run_time=0.2)
            if i:
                self.play(Write(calc[index - 1]), run_time=0.15)
            self.play(
                TransformFromCopy(A.cell(i, i), calc[index].set_color(COEFFICIENT)),
                run_time=0.5,
            )
            self.play(FadeOut(guide), run_time=0.15)
        self.play(Write(calc[-2:]), run_time=0.4)
        self.stop("E02_trace_result")

    def trace_properties(self):
        self.new_slide("خصائص أثر المصفوفة", related=True)
        a = r"\begin{bmatrix}1&2\\3&4\end{bmatrix}"
        b = r"\begin{bmatrix}5&6\\7&8\end{bmatrix}"
        total = r"\begin{bmatrix}6&8\\10&12\end{bmatrix}"
        self.property_page(
            "أثر مجموع مصفوفتين",
            r"\operatorname{tr}(A+B)=\operatorname{tr}(A)+\operatorname{tr}(B)",
            36,
        )
        self.two_sides(
            [
                [
                    r"\operatorname{tr}(A+B)=",
                    r"\operatorname{tr}\left(" + a + "+" + b + r"\right)",
                ],
                ["=", r"\operatorname{tr}\left(" + total + r"\right)"],
                ["=6+12=", "18"],
            ],
            [
                [
                    r"\operatorname{tr}(A)+\operatorname{tr}(B)=",
                    r"\operatorname{tr}\left("
                    + a
                    + r"\right)+\operatorname{tr}\left("
                    + b
                    + r"\right)",
                ],
                ["=(1+4)+(5+8)=", "18"],
            ],
            "TRP01_sum",
            size=29,
        )

        self.property_page(
            "أثر محورة المصفوفة", r"\operatorname{tr}(A^T)=\operatorname{tr}(A)"
        )
        at = r"\begin{bmatrix}1&3\\2&4\end{bmatrix}"
        self.two_sides(
            [
                [
                    r"\operatorname{tr}(A^T)=",
                    r"\operatorname{tr}\left(\left(",
                    a,
                    r"\right)^T\right)",
                ],
                ["=", r"\operatorname{tr}\left(", at, r"\right)"],
                ["=1+4=", "5"],
            ],
            [
                [r"\operatorname{tr}(A)=", r"\operatorname{tr}\left(" + a + r"\right)"],
                ["=1+4=", "5"],
            ],
            "TRP02_transpose",
            {("left", 1): [(0, 2, 2)]},
        )

        self.property_page(
            "أثر الضرب في عدد ثابت", r"\operatorname{tr}(kA)=k\operatorname{tr}(A)"
        )
        self.two_sides(
            [
                [
                    r"\operatorname{tr}(3A)=",
                    r"\operatorname{tr}\left(3" + a + r"\right)",
                ],
                ["=", r"\operatorname{tr}\begin{bmatrix}3&6\\9&12\end{bmatrix}"],
                ["=3+12=", "15"],
            ],
            [
                [
                    r"3\operatorname{tr}(A)=",
                    r"3\operatorname{tr}\left(" + a + r"\right)",
                ],
                ["=3(1+4)=", "15"],
            ],
            "TRP03_scalar",
        )

        self.property_page(
            "أثر حاصل الضرب", r"\operatorname{tr}(AB)=\operatorname{tr}(BA)"
        )
        a = r"\begin{bmatrix}1&2\\0&1\end{bmatrix}"
        b = r"\begin{bmatrix}2&0\\3&1\end{bmatrix}"
        self.two_sides(
            [
                [
                    r"\operatorname{tr}(AB)=",
                    r"\operatorname{tr}\left(" + a + b + r"\right)",
                ],
                ["=", r"\operatorname{tr}\begin{bmatrix}8&2\\3&1\end{bmatrix}"],
                ["=8+1=", "9"],
            ],
            [
                [
                    r"\operatorname{tr}(BA)=",
                    r"\operatorname{tr}\left(" + b + a + r"\right)",
                ],
                ["=", r"\operatorname{tr}\begin{bmatrix}2&4\\3&7\end{bmatrix}"],
                ["=2+7=", "9"],
            ],
            "TRP04_product",
            size=30,
        )

    def polynomial_definition(self):
        self.new_slide("كثيرة الحدود في المصفوفات")
        note = self.definition_note(
            "يمكن إجراء عملية تعويض بمصفوفة مربعة في كثيرة حدود للحصول على مصفوفة جديدة.",
            size=26,
            max_width=11.8,
            max_height=0.65,
        )
        self.show(note)
        self.teaching_pause("P01_definition_text")
        scalar = self.formula(r"p(x)=a_0+a_1x+a_2x^2+\cdots+a_nx^n", 0.7, 39)
        self.show(scalar)
        self.stop("P01_scalar")
        matrix_form = self.formula(
            r"p(A)=a_0I+a_1A+a_2A^2+\cdots+a_nA^n", -0.65, 39, ACCENT
        )
        self.play(TransformFromCopy(scalar, matrix_form), run_time=0.85)
        reason = MathTex(
            r"x^0=1", r"\quad\longrightarrow\quad", r"A^0=I", font_size=33
        ).move_to([0, -1.85, 0])
        self.show(reason[0])
        self.show(reason[1], time=0.25)
        self.play(TransformFromCopy(reason[0], reason[2]), run_time=0.6)
        constant = MathTex(
            r"a_0A^0",
            "=",
            r"a_0I",
            "=",
            r"\begin{bmatrix}a_0&0\\0&a_0\end{bmatrix}",
            font_size=33,
        ).move_to([0, -2.9, 0])
        self.play(TransformFromCopy(scalar, constant[0]), run_time=0.5)
        self.show(constant[1], time=0.2)
        self.play(TransformFromCopy(reason[2], constant[2]), run_time=0.5)
        self.show(constant[3], time=0.2)
        self.play(TransformFromCopy(constant[2], constant[4]), run_time=0.6)
        self.stop("P01_constant_identity")

    def example_three(self):
        self.example_start(3, "كثيرة الحدود في المصفوفات")
        given = self.formula(
            r"A=\begin{bmatrix}1&1\\0&2\end{bmatrix},\qquad p(x)=x^2+x-2", 1.35, 31
        )
        sub = self.formula(r"p(A)=A^2+A-2I", 0.35, 33, ACCENT)
        self.show(given, sub)
        self.stop("E03_substitute")
        square = MathTex(
            "A^2=",
            r"\begin{bmatrix}1&1\\0&2\end{bmatrix}",
            r"\begin{bmatrix}1&1\\0&2\end{bmatrix}",
            "=",
            r"\begin{bmatrix}1&3\\0&4\end{bmatrix}",
            font_size=29,
        ).move_to([0, -0.65, 0])
        self.show(square[:4])
        self.play(TransformFromCopy(square[1:3], square[4]), run_time=0.65)
        self.stop("E03_A2_result")
        self.play(
            square.animate.scale(0.77).move_to([3.55, 0.35, 0]),
            sub.animate.scale(0.85).move_to([-3.7, 0.35, 0]),
            run_time=0.55,
        )
        M = matrix([[1, 3], [0, 4]], size=28, h_buff=0.35, v_buff=0.3)
        N = matrix([[1, 1], [0, 2]], size=28, h_buff=0.35, v_buff=0.3)
        I = matrix([[1, 0], [0, 1]], size=28, h_buff=0.35, v_buff=0.3)
        R = matrix([[0, 4], [0, 4]], size=28, h_buff=0.35, v_buff=0.3)
        R.entries.set_opacity(0)
        terms = VGroup(
            math("p(A)=", 28), M, math("+", 28), N, math("-2", 28), I, math("=", 28), R
        ).arrange(RIGHT, buff=0.24)
        self.fit_width(terms, 12).move_to([0, -1.25, 0])
        self.show(terms)
        for i in range(2):
            for j in range(2):
                guides = VGroup(
                    *[highlight(Q.cell(i, j), COEFFICIENT, 0.05) for Q in [M, N, I, R]]
                )
                calc = MathTex(
                    M.values[i][j],
                    "+",
                    N.values[i][j],
                    "-2",
                    r"\cdot",
                    I.values[i][j],
                    "=",
                    R.values[i][j],
                    font_size=30,
                ).move_to([0, -2.85, 0])
                panel = self.calculation_panel(calc)
                self.play(Create(guides), FadeIn(panel), Write(calc), run_time=0.45)
                self.land_value(calc[-1], R.cell(i, j), run_time=0.4)
                self.play(FadeOut(guides), FadeOut(panel), FadeOut(calc), run_time=0.2)
        self.play(Create(highlight(R, COEFFICIENT, 0.1)), run_time=0.3)
        self.stop("E03_polynomial_result")

    def polynomial_properties(self):
        self.new_slide("خصائص مهمة في كثيرات الحدود", related=True)
        properties = [
            ("جمع وطرح كثيرات الحدود", r"(p\pm q)(A)=p(A)\pm q(A)"),
            ("ضرب كثيرات الحدود", r"(pq)(A)=p(A)q(A)"),
            ("تبادل كثيرات الحدود في المصفوفة نفسها", r"p(A)q(A)=q(A)p(A)"),
        ]
        for index, (text, tex) in enumerate(properties):
            y = 1.60 - index * 1.75
            subtitle = self.fit_width(ar(text, 26, WHITE, WEIGHT_BOLD), 12)
            subtitle.to_edge(RIGHT, buff=0.68).set_y(y)
            equation = self.formula(tex, y - 0.85, 37, WHITE)
            panel = self.calculation_panel(
                equation, min_width=max(5.0, equation.width + 0.65), color=WHITE
            )
            self.show(subtitle, time=0.35)
            self.show(VGroup(panel, equation), time=0.45)
            self.stop(f"PP0{index+1}_property")

    def board_slide(self, number, data, question, homework=False):
        self.clean(keep=tuple(x for x in (self.header, self.heading) if x is not None))
        if homework:
            self.homework(number)
        else:
            heading = ar("تمرين " + str(number), 32, ACCENT, WEIGHT_BOLD)
            heading.to_edge(RIGHT, buff=0.6).set_y(3.12)
            if self.heading is not None:
                self.play(ReplacementTransform(self.heading, heading), run_time=0.35)
            else:
                self.show(heading, time=0.3)
            self.heading = heading
        given = math(data, 30 if homework else 28)
        separator = math(r"\quad;\quad", 28)
        ask = math(question, 30 if homework else 28, COEFFICIENT)
        line = VGroup(given, separator, ask).arrange(RIGHT, buff=0.52)
        self.fit_width(line, 11.8)
        if homework:
            line.move_to([0, 0.15, 0])
        else:
            line.to_edge(LEFT, buff=0.62).set_y(2.35)
        self.show(line)
        self.stop(
            ("H" if homework else "EX") + f"{number:02d}_question", "board solution"
        )

    def exercises(self):
        self.clean(keep=(self.header,))
        if self.header is not None:
            self.board_header_center = self.header.get_center().copy()
            self.play(
                self.header.animate.shift(UP * 0.42).set_opacity(0), run_time=0.35
            )
        intro = ar("تمارين متنوعة", 46, WHITE, WEIGHT_BOLD).move_to([0, 0.2, 0])
        self.show(intro)
        self.stop("EX00_section")
        target = ar("تمارين متنوعة", 32, ACCENT, WEIGHT_BOLD)
        target.to_edge(RIGHT, buff=0.6).set_y(3.12)
        self.play(Transform(intro, target), run_time=0.6)
        self.heading = intro
        questions = [
            (
                r"A=\begin{bmatrix}0&\sin\theta\\\cos\theta&1\end{bmatrix},\quad A=A^T,\quad 0\le\theta\le2\pi",
                r"\theta=?",
            ),
            (
                r"B=\begin{bmatrix}1&2&0\\2&-1&0\\0&0&1\end{bmatrix}",
                r"\frac15(-B^2+B+5I)_{21}=?",
            ),
            (
                r"D=\begin{bmatrix}n&0&-n\\n&-n&n\\0&0&1\end{bmatrix}",
                r"(D^2-D-n^2I)_{11}=?",
            ),
            (
                r"A=[a_{ij}]_{7\times7},\quad B=[b_{ij}]_{7\times7},\quad D=B^TA",
                r"d_{51}=?",
            ),
            (
                r"A=\begin{bmatrix}3&0\\-1&2\\1&1\end{bmatrix},\quad B=\begin{bmatrix}1&4&2\\3&1&5\end{bmatrix},\quad C=\begin{bmatrix}6&1&3\\-1&1&3\\4&1&3\end{bmatrix}",
                r"\operatorname{tr}((CB^T)^TA)=?",
            ),
            (
                r"A=\begin{bmatrix}2&2\\3&4\end{bmatrix},\quad (A+B)^T=\begin{bmatrix}1&5\\-2&3\end{bmatrix}",
                r"B=?",
            ),
            (
                r"A=\begin{bmatrix}1&2&-1\\4&0&3\\1&1&2\end{bmatrix},\quad x\operatorname{tr}(xI_n-2A)+3=0",
                r"x=?",
            ),
        ]
        for number, (data, question) in enumerate(questions, 1):
            self.board_slide(number, data, question)

    def homework_section(self):
        self.clean(keep=(self.header,))
        if self.header is not None:
            if hasattr(self, "board_header_center"):
                self.play(
                    self.header.animate.move_to(self.board_header_center).set_opacity(
                        1
                    ),
                    run_time=0.45,
                )
            else:
                self.play(self.header.animate.set_opacity(1), run_time=0.3)
        self.board_slide(
            1,
            r"A=\begin{bmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{bmatrix},\quad A+A^T=I,\quad0\le\theta\le2\pi",
            r"\theta=?",
            homework=True,
        )
        self.board_slide(
            2,
            r"A=\begin{bmatrix}a&b\\c&d\end{bmatrix},\quad P(x)=x^2-(a+d)x+(ad-bc)",
            r"P(A)=?",
            homework=True,
        )


    def transpose_application(self):
        transpose_application(self)

    def trace_application(self):
        trace_application(self)
