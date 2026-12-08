"""
Lecture 1-1 — Matrix
Refactored against the reusable Lecture Framework.

IMPORTANT:
- Scientific/visual content is preserved from the approved v10 baseline.
- Arabic definitions remain on the stable plain MarkupText/Pango path.
- Framework code is now separated from lecture-specific content.

Run:
    manim -pql lecture_1_1_framework.py MatrixLecture
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image as PILImage

ASSET = Path(__file__).resolve().parent / 'assets' / 'starry_night.jpg'
if not ASSET.is_file():
    ASSET = ASSET.with_name('pixel_grid.png')

from chapter_applications import entry_rule_application
import random
import numpy as np
from manim import *

from lecture_framework import (
    CourseLecture,
    BG,
    ACCENT,
    MUTED,
    WARM,
    COEFFICIENT,
    VARIABLE,
    DELETE,
    WEIGHT_REGULAR,
    WEIGHT_BOLD,
    ar,
    en,
    math,
    at,
    place_back_to_back,
    start_from_center,
    rtl_text_box,
    bracket_pair,
    EntryMatrix,
    matrix,
    uniform_row_box,
    uniform_col_box,
    labeled_matrix,
    result,
    highlight,
)

def full_definition_paragraph():
    """
    The definition itself is now ONE text block in the source code.
    Wrapping and fitting are handled automatically by rtl_text_box().
    """
    definition_text = (
        "المصفوفة هي منظومة أو قائمة من العناصر مرتبة على شكل مستطيل، "
        "وتتكون من صفوف عددها m وأعمدة عددها n، حيث أن m × n وتُقرأ m في n "
        "وهو نوع المصفوفة أو حجم المصفوفة أو أبعاد المصفوفة."
    )

    return rtl_text_box(
        definition_text,
        max_width=5.9,
        max_height=2.30,
        font_size=29,
        min_font_size=24,
        color=WHITE,
        line_spacing=0.16,
    )


class MatrixLecture(CourseLecture):
    COURSE_CODE = "MATH III – GS203"
    COURSE_AR = "رياضة 3"
    CHAPTER_AR = "الباب الأول — المصفوفات وجبر المصفوفات"
    LECTURE_AR = "المحاضرة 1-1 — المصفوفة"
    LECTURE_EN = "Lecture 1-1"
    INSTRUCTOR_AR = "م. محمد كميل"

    def construct(self):
        self.next_section("A Prelude")
        self.prelude()
        self.next_section("B Formal intro")
        self.formal_intro()
        self.next_section("C Definition")
        self.matrix_definition()
        self.next_section("D Example 1")
        self.example_one()
        self.next_section("E Example 2")
        self.rule_matrix_example()
        self.next_section("Application 1 — entry rule")
        self.entry_rule_application()
        self.next_section("F Example 3")
        self.indexing()
        self.next_section("G Application 2")
        self.application_one()
        self.next_section("H Vectors")
        self.vectors()
        self.next_section("I Square matrix")
        self.square_matrix()
        self.next_section("J Submatrices")
        self.submatrices()
        self.next_section("K Equality")
        self.equality()
        self.next_section("L Exercises")
        self.exercises()
        self.next_section("M Theory")
        self.theoretical_test()
        self.next_section("N Homework")
        self.homework_section()

    # ============================================================
    # PART A — PRELUDE: table entries preserve exact positions P01–P03.
    # ============================================================
    def prelude(self):

        # ------------------------------------------------------------

        # P01 — Grade table

        # ------------------------------------------------------------

        values = [[85, 90], [78, 82], [92, 88]]

        number_cells = [
            [
                at(math(str(v), 44), [-0.25, 2.15][j], [0.4, -0.55, -1.5][i])
                for j, v in enumerate(row)
            ]
            for i, row in enumerate(values)
        ]

        numbers = VGroup(*[c for row in number_cells for c in row])

        words = VGroup(
            *[
                at(en(t, 27, WHITE, WEIGHT_BOLD), x, 1.35)
                for t, x in [("Student", -2.65), ("Math", -0.25), ("Physics", 2.15)]
            ],
            *[
                at(en(t, 27, WHITE, WEIGHT_REGULAR), -2.65, y)
                for t, y in [("Ahmed", 0.4), ("Mohamed", -0.55), ("Ali", -1.5)]
            ],
        )

        grid = VGroup(
            *[
                Line([-3.85, y, 0], [3.35, y, 0], color=MUTED, stroke_width=1.4)
                for y in [1.85, 0.9, -0.05, -1, -2]
            ],
            *[
                Line([x, 1.85, 0], [x, -2, 0], color=MUTED, stroke_width=1.4)
                for x in [-3.85, -1.45, 0.95, 3.35]
            ],
        )

        self.show(grid, words, numbers)

        self.grade_snapshot=VGroup(grid,words,numbers).copy()

        self.stop("P01_table")

        self.play(
            numbers.animate.set_color(ACCENT),
            words.animate.set_opacity(0.2),
            grid.animate.set_opacity(0.3),
        )

        self.pulse(numbers)

        self.stop("P01_focus")

        # ------------------------------------------------------------

        # P02 — Hide table, center numbers, reduce column spacing

        # ------------------------------------------------------------

        self.play(FadeOut(words), FadeOut(grid), run_time=0.6)

        compact_x = [-0.58, 0.58]

        compact_y = [0.72, 0, -0.72]

        self.play(
            *[
                number_cells[i][j].animate.move_to([compact_x[j], compact_y[i], 0])
                for i in range(3)
                for j in range(2)
            ],
            run_time=0.85,
        )

        self.play(numbers.animate.set_color(WHITE), run_time=0.25)

        self.stop("P02_compact_positions")

        brackets = bracket_pair(
            numbers.get_left()[0] - 0.28,
            numbers.get_right()[0] + 0.28,
            numbers.get_bottom()[1] - 0.20,
            numbers.get_top()[1] + 0.20,
        )

        matrix_title_ar = ar("مصفوفة", 38, WHITE, WEIGHT_BOLD)

        matrix_title_en = en("Matrix", 27, MUTED, WEIGHT_REGULAR)

        matrix_title = VGroup(matrix_title_ar, matrix_title_en).arrange(DOWN, buff=0.06)

        matrix_title.move_to([0, 2.05, 0])

        self.play(Create(brackets), FadeIn(matrix_title), run_time=0.6)

        self.stop("P03_matrix")

        # ------------------------------------------------------------

        # P04 — Repeat row/column identification for all 6 entries

        # ------------------------------------------------------------

        students_ar = ["Ahmed", "Mohamed", "Ali"]

        subjects_ar = ["Math", "Physics"]

        active_guides = None
        active_labels = None
        for i in range(3):
            for j in range(2):
                row = VGroup(*number_cells[i])
                col = VGroup(*[r[j] for r in number_cells])
                cell = number_cells[i][j]
                guides = VGroup(
                    highlight(row, WARM),
                    highlight(col, ACCENT),
                    highlight(cell, COEFFICIENT, buff=0.08),
                )
                subject_label = ar(subjects_ar[j],25,ACCENT,WEIGHT_REGULAR).next_to(col,DOWN,buff=.55)
                student_label = ar(students_ar[i],25,WARM,WEIGHT_REGULAR).next_to(row,LEFT,buff=.48)
                labels = VGroup(subject_label,student_label)
                colors = [
                    number_cells[ii][jj].animate.set_color(
                        COEFFICIENT if (ii,jj)==(i,j) else
                        WARM if ii==i else ACCENT if jj==j else WHITE
                    ) for ii in range(3) for jj in range(2)
                ]
                if active_guides is None:
                    active_guides=guides;active_labels=labels
                    self.play(Create(active_guides),FadeIn(active_labels),*colors,run_time=.32)
                else:
                    # The same boxes slide together; no disappearance between entries.
                    self.play(Transform(active_guides,guides),Transform(active_labels,labels),
                              *colors,run_time=.38,rate_func=smooth)
                self.stop(f"P04_position_{i+1}{j+1}")
        self.play(FadeOut(active_guides),FadeOut(active_labels),numbers.animate.set_color(WHITE),run_time=.25)

        self.play(FadeOut(VGroup(numbers, brackets, matrix_title)), run_time=0.45)

        # ------------------------------------------------------------

        # P05 — Three-equation linear system

        # ------------------------------------------------------------

        self.digital_image_scene()
        self.system_lead_in()

        lhs = [
            MathTex("2", "x", "+3", "y", "-2", "z", font_size=50),
            MathTex("4", "x", "-5", "y", "+2", "z", font_size=50),
            MathTex("3", "x", "+2", "y", "+6", "z", font_size=50),
        ]

        equals = [math("=", 50) for _ in range(3)]

        rhs = [math(v, 50) for v in ["7", "1", "9"]]

        rows = VGroup(
            *[
                VGroup(lhs[i], equals[i], rhs[i]).arrange(RIGHT, buff=0.30)
                for i in range(3)
            ]
        )

        rows.arrange(DOWN, aligned_edge=RIGHT, buff=0.46)

        self.show(rows)

        self.stop("P05_system")

        # Both sides color + pulse together

        self.play(
            *[l.animate.set_color(ACCENT) for l in lhs],
            *[r.animate.set_color(WARM) for r in rhs],
            run_time=0.45,
        )

        self.play(
            Indicate(VGroup(*lhs), color=ACCENT, scale_factor=1.03),
            Indicate(VGroup(*rhs), color=WARM, scale_factor=1.03),
            run_time=0.65,
        )

        self.stop("P06_sides")

        # ------------------------------------------------------------

        # P07 — Move both sides away from equality, merge equality

        # ------------------------------------------------------------

        y_positions = [0.95, 0, -0.95]

        left_positions = [[-1.48, y, 0] for y in y_positions]

        right_positions = [[1.48, y, 0] for y in y_positions]

        # Move both sides first; the surviving equality sign will be positioned

        # after the future matrix brackets exist, so it can be centered exactly.

        self.play(
            *[FadeOut(eq) for eq in equals[1:]],
            *[lhs[i].animate.move_to(left_positions[i]) for i in range(3)],
            *[rhs[i].animate.move_to(right_positions[i]) for i in range(3)],
            run_time=0.9,
        )

        left_column = VGroup(*lhs)

        right_column = VGroup(*rhs)

        left_brackets = bracket_pair(
            left_column.get_left()[0] - 0.20,
            left_column.get_right()[0] + 0.20,
            left_column.get_bottom()[1] - 0.18,
            left_column.get_top()[1] + 0.18,
            color=WHITE,
        )

        right_brackets = bracket_pair(
            right_column.get_left()[0] - 0.20,
            right_column.get_right()[0] + 0.20,
            right_column.get_bottom()[1] - 0.18,
            right_column.get_top()[1] + 0.18,
            color=WHITE,
        )

        # Exact midpoint between the two bracketed column structures.

        equality_x = (left_brackets.get_right()[0] + right_brackets.get_left()[0]) / 2

        self.play(
            Create(left_brackets),
            Create(right_brackets),
            equals[0].animate.move_to([equality_x, 0, 0]).set_color(WHITE),
            *[l.animate.set_color(WHITE) for l in lhs],
            *[r.animate.set_color(WHITE) for r in rhs],
            run_time=0.6,
        )

        self.stop("P08_columns")

        # ------------------------------------------------------------

        # P09 — Lift old grouped form upward

        # ------------------------------------------------------------

        old_group = VGroup(
            left_brackets, left_column, equals[0], right_brackets, right_column
        )

        # Keep the old bracketed system exactly centered on the screen,
        # but lift it higher to create a clear construction area below.
        old_target_center = np.array([0.0, 1.65, 0.0])
        old_shift = old_target_center - old_group.get_center()

        self.play(old_group.animate.shift(old_shift), run_time=0.7)

        self.stop("P09_old_up")

        # ------------------------------------------------------------

        # P10 — Build the matrix equation from the old form

        # ------------------------------------------------------------

        coeff_values = [
            [2, 3, -2],
            [4, -5, 2],
            [3, 2, 6],
        ]

        coeff = matrix(
            coeff_values,
            size=48,
            h_buff=0.50,
            v_buff=0.38,
            color=WHITE,
        )

        variables = matrix(
            [["x"], ["y"], ["z"]],
            size=48,
            v_buff=0.38,
            color=WHITE,
        )

        final_equal = math("=", 50, WHITE)

        rhs_target = matrix(
            [[7], [1], [9]],
            size=48,
            v_buff=0.38,
            color=WHITE,
        )

        final_layout = VGroup(coeff, variables, final_equal, rhs_target).arrange(
            RIGHT, buff=0.34
        )

        # Build the new matrix form lower on the screen and centered exactly
        # on x = 0, leaving generous vertical separation from the old form.
        final_layout.move_to([0.0, -1.45, 0.0])

        # Coefficients and variables are explicit in all three equations,

        # so every source token can be extracted directly into A and X.

        coeff_source_indices = [0, 2, 4]

        coeff_tokens = VGroup(
            *[lhs[i][j] for i in range(3) for j in coeff_source_indices]
        )

        variable_tokens = VGroup(*[lhs[i][j] for i in range(3) for j in [1, 3, 5]])

        rhs_tokens = VGroup(*rhs)

        # 1) Coefficients: focus -> extract -> neutral target.

        self.play(coeff_tokens.animate.set_color(COEFFICIENT), run_time=0.35)

        self.play(
            *[
                TransformFromCopy(
                    lhs[i][coeff_source_indices[j]],
                    coeff.cell(i, j),
                )
                for i in range(3)
                for j in range(3)
            ],
            Create(coeff.brackets),
            run_time=1.15,
        )

        self.add(coeff)

        self.play(coeff_tokens.animate.set_color(WHITE), run_time=0.25)

        self.stop("P10_coeff")

        # 2) Variables: focus -> extract -> neutral target.

        self.play(variable_tokens.animate.set_color(VARIABLE), run_time=0.35)

        self.play(
            TransformFromCopy(lhs[0][1], variables.cell(0, 0)),
            TransformFromCopy(lhs[0][3], variables.cell(1, 0)),
            TransformFromCopy(lhs[0][5], variables.cell(2, 0)),
            Create(variables.brackets),
            run_time=0.9,
        )

        self.add(variables)

        self.play(variable_tokens.animate.set_color(WHITE), run_time=0.25)

        self.stop("P10_var")

        # 3) Equality and constants: focus -> extract -> neutral target.

        self.play(
            rhs_tokens.animate.set_color(WARM),
            equals[0].animate.set_color(WARM),
            run_time=0.35,
        )

        self.play(
            TransformFromCopy(equals[0], final_equal),
            *[TransformFromCopy(rhs[i], rhs_target.cell(i, 0)) for i in range(3)],
            Create(rhs_target.brackets),
            run_time=0.95,
        )

        self.add(final_equal, rhs_target)

        self.play(
            rhs_tokens.animate.set_color(WHITE),
            equals[0].animate.set_color(WHITE),
            run_time=0.25,
        )

        self.stop("P10_rhs")

        # ------------------------------------------------------------

        # P10B — Name the three matrices before the old form disappears

        # ------------------------------------------------------------

        brace_A = Brace(coeff, DOWN, buff=0.12).set_color(MUTED)

        brace_X = Brace(variables, DOWN, buff=0.12).set_color(MUTED)

        brace_B = Brace(rhs_target, DOWN, buff=0.12).set_color(MUTED)

        label_A = math("A", 34, WHITE).next_to(brace_A, DOWN, buff=0.06)

        label_X = math("X", 34, WHITE).next_to(brace_X, DOWN, buff=0.06)

        label_B = math("B", 34, WHITE).next_to(brace_B, DOWN, buff=0.06)

        matrix_names = VGroup(
            brace_A,
            label_A,
            brace_X,
            label_X,
            brace_B,
            label_B,
        )

        self.play(
            GrowFromCenter(brace_A),
            FadeIn(label_A),
            GrowFromCenter(brace_X),
            FadeIn(label_X),
            GrowFromCenter(brace_B),
            FadeIn(label_B),
            run_time=0.65,
        )

        self.stop("P10_matrix_names")

        # ------------------------------------------------------------

        # P11 — Remove old form, center new form, show AX=B and title

        # ------------------------------------------------------------

        target_center = np.array([0, -0.15, 0])

        shift_vector = target_center - final_layout.get_center()

        self.play(
            FadeOut(old_group),
            final_layout.animate.shift(shift_vector),
            matrix_names.animate.shift(shift_vector),
            run_time=0.8,
        )

        axb = math(r"AX = B", 38, WHITE)

        system_ar = ar("منظومة خطية", 38, WHITE, WEIGHT_BOLD)

        system_en = en("Linear System", 27, MUTED, WEIGHT_REGULAR)

        system_title = VGroup(system_ar, system_en).arrange(DOWN, buff=0.06)

        axb.next_to(final_layout, UP, buff=0.48)

        system_title.next_to(axb, UP, buff=0.18)

        self.play(FadeIn(system_title), Write(axb), run_time=0.7)

        self.stop("P11_final")


        # P12 — Final conceptual bridge: Matrix ↔ Linear System

        # Keep both concepts at full size; only place them side by side.

        # ------------------------------------------------------------

        system_scene = VGroup(system_title, axb, final_layout, matrix_names)

        divider = Line(
            [0.5, -3.0, 0],
            [0.5, 3.0, 0],
            color=MUTED,
            stroke_width=1,
        ).set_opacity(0.2)

        # Move the complete linear-system scene horizontally only.

        # No scaling is applied, so the visual hierarchy and sizes remain unchanged.

        system_target_x = -3.45

        system_shift = np.array(
            [
                system_target_x - system_scene.get_center()[0],
                0,
                0,
            ]
        )

        self.play(
            system_scene.animate.shift(system_shift),
            Create(divider),
            run_time=0.85,
        )

        # Bring back the matrix introduced at the beginning of the prelude.

        # Its matrix body is aligned vertically with the final AX=B matrix equation.

        concept_matrix = matrix(
            [[85, 90], [78, 82], [92, 88]],
            x=3.45,
            y=final_layout.get_center()[1],
            size=44,
            h_buff=0.60,
            v_buff=0.45,
            color=WHITE,
        )

        concept_matrix_ar = ar("مصفوفة", 38, WHITE, WEIGHT_BOLD)

        concept_matrix_en = en("Matrix", 27, MUTED, WEIGHT_REGULAR)

        concept_matrix_title = VGroup(concept_matrix_ar, concept_matrix_en).arrange(
            DOWN, buff=0.06
        )

        # Align the two concept titles horizontally as well.

        concept_matrix_title.move_to(
            [
                3.45,
                system_title.get_center()[1],
                0,
            ]
        )

        self.play(
            FadeIn(concept_matrix.entries),
            Create(concept_matrix.brackets),
            FadeIn(concept_matrix_title),
            run_time=0.8,
        )

        self.stop("P12_matrix_system_bridge")

        self.wait(1)

    def digital_image_scene(self):
        title=ar('الصورة الرقمية',38,WHITE,WEIGHT_BOLD).move_to([0,2.95,0])
        picture=ImageMobject(str(ASSET)).set_height(4.6).move_to([0,-.1,0])
        self.play(FadeIn(title),FadeIn(picture),run_time=.5)
        self.wait(.45)
        self.teaching_pause("IMG00_image")
        source=PILImage.open(ASSET).convert('RGB')
        x,y,w,h=662,34,240,240
        center=picture.get_center()+np.array([(x+w/2-source.width/2)*picture.width/source.width,
                    (source.height/2-y-h/2)*picture.height/source.height,0])
        selection=Rectangle(width=w*picture.width/source.width,height=h*picture.height/source.height,
                            color=COEFFICIENT,stroke_width=2.5).move_to(center)
        self.play(Create(selection),run_time=.45)
        self.wait(.2)
        crop=source.crop((x,y,x+w,y+h))
        zoom=ImageMobject(np.array(crop)).set_height(selection.height).move_to(center)
        self.add(zoom);self.add(selection)
        target=Rectangle(width=4.1,height=4.1,color=COEFFICIENT,stroke_width=2.5).move_to([0,-.1,0])
        self.play(FadeOut(picture),zoom.animate.set_height(4.1).move_to([0,-.1,0]),
                  Transform(selection,target),run_time=1.0,rate_func=smooth)
        rgb=np.array(crop.resize((5,5),PILImage.Resampling.BOX))
        intensity=np.array(PILImage.fromarray(rgb).convert('L'))
        cells=VGroup();numbers=VGroup();step=.82
        for i in range(5):
            for j in range(5):
                pos=np.array([(j-2)*step,-.1+(2-i)*step,0])
                color=rgb_to_color(rgb[i,j]/255.)
                cell=Square(side_length=step,stroke_width=0,fill_color=color,fill_opacity=1).move_to(pos)
                cells.add(cell)
                value=math(str(int(intensity[i,j])),29,WHITE if intensity[i,j]<145 else BLACK).move_to(pos)
                numbers.add(value)
        grid=VGroup(*[Line([-2.05,-2.15+k*step,0],[2.05,-2.15+k*step,0],color=WHITE,stroke_width=1,stroke_opacity=.6) for k in range(6)],
                    *[Line([-2.05+k*step,-2.15,0],[-2.05+k*step,1.95,0],color=WHITE,stroke_width=1,stroke_opacity=.6) for k in range(6)])
        self.play(FadeOut(zoom),FadeIn(cells),FadeOut(selection),run_time=.5)
        self.play(Create(grid),run_time=.45)
        self.wait(.2)
        gray=cells.copy()
        for k,cell in enumerate(gray):
            level=float(intensity[k//5,k%5])/255.
            cell.set_fill(rgb_to_color([level]*3),opacity=1)
        self.play(Transform(cells,gray),run_time=.5)
        self.play(LaggedStart(*[FadeIn(n) for n in numbers],lag_ratio=.015),run_time=.65)
        self.wait(.2)
        self.play(FadeOut(cells),numbers.animate.set_color(WHITE),run_time=.5)
        self.play(FadeOut(grid),run_time=.35)
        brackets=bracket_pair(numbers.get_left()[0]-.24,numbers.get_right()[0]+.24,
                              numbers.get_bottom()[1]-.2,numbers.get_top()[1]+.2)
        matrix_title=VGroup(ar('مصفوفة',38,WHITE,WEIGHT_BOLD),
                            en('Matrix',27,MUTED,WEIGHT_REGULAR)).arrange(DOWN,buff=.06)
        matrix_title.move_to(title)
        self.play(Create(brackets),ReplacementTransform(title,matrix_title),run_time=.45)
        self.stop('IMG01_values_matrix')
        image_title=ar('الصورة الرقمية',38,WHITE,WEIGHT_BOLD).move_to(title)
        self.play(FadeOut(brackets),FadeOut(numbers),FadeIn(gray),Create(grid),
                  ReplacementTransform(matrix_title,image_title),run_time=.55)
        colored=gray.copy()
        for k,cell in enumerate(colored):cell.set_fill(rgb_to_color(rgb[k//5,k%5]/255.),opacity=1)
        self.play(Transform(gray,colored),run_time=.45)
        self.play(FadeOut(gray),FadeOut(grid),FadeIn(zoom),run_time=.45)
        self.play(zoom.animate.set_height(h*picture.height/source.height).move_to(center),
                  FadeIn(picture),run_time=.9,rate_func=smooth)
        self.remove(zoom)
        self.stop('IMG02_return_image')
        self.play(FadeOut(picture),FadeOut(image_title),run_time=.4)

    def system_lead_in(self):
        examples=VGroup(*[ar(t,29,WHITE,WEIGHT_BOLD) for t in
                         ['دائرة كهربائية','نظام إنشائي','نظام تحكم']]).arrange(DOWN,buff=.16).move_to([0,2.45,0])
        inputs=RoundedRectangle(width=2.4,height=1.25,corner_radius=.12,color=ACCENT,stroke_width=2).move_to([-4.5,0,0])
        system=RoundedRectangle(width=2.8,height=1.8,corner_radius=.12,color=WHITE,stroke_width=2).move_to([0,0,0])
        outputs=RoundedRectangle(width=2.4,height=1.25,corner_radius=.12,color=WARM,stroke_width=2).move_to([4.5,0,0])
        labels=VGroup(ar('مدخلات',29,ACCENT,WEIGHT_BOLD).move_to(inputs),
                      ar('منظومة',32,WHITE,WEIGHT_BOLD).move_to(system),
                      ar('مخرجات',29,WARM,WEIGHT_BOLD).move_to(outputs))
        left=Arrow(inputs.get_right(),system.get_left(),buff=.18,color=ACCENT,stroke_width=2.5)
        right=Arrow(system.get_right(),outputs.get_left(),buff=.18,color=WARM,stroke_width=2.5)
        diagram=VGroup(inputs,system,outputs,labels,left,right)
        self.play(FadeIn(examples),Create(inputs),Create(system),Create(outputs),FadeIn(labels),GrowArrow(left),GrowArrow(right),run_time=.65)
        self.teaching_pause("SYS01_diagram")
        for _ in range(2):
            incoming=VGroup(*[Dot(left.get_start()+UP*d,radius=.055,color=ACCENT) for d in [-.17,0,.17]])
            outgoing=VGroup(*[Dot(right.get_start()+UP*d,radius=.055,color=WARM) for d in [-.17,0,.17]])
            self.add(incoming)
            self.play(incoming.animate.shift(RIGHT*(left.get_end()[0]-left.get_start()[0])),run_time=.5,rate_func=linear)
            self.remove(incoming);self.add(outgoing)
            self.play(outgoing.animate.shift(RIGHT*(right.get_end()[0]-right.get_start()[0])),run_time=.5,rate_func=linear)
            self.remove(outgoing)
        self.wait(.35)
        self.teaching_pause("SYS02_flow")
        self.play(FadeOut(diagram),FadeOut(examples),run_time=.45)




    # ============================================================
    # PART B — FORMAL INTRO, then immutable persistent header.
    # ============================================================
    def formal_intro(self):
        # Remove the completed prelude before the formal lecture identity appears.
        self.clean()

        # ============================================================
        # INTRO OBJECTS
        # ============================================================
        chapter_ar = ar(
            "الباب الأول — المصفوفات وجبر المصفوفات",
            24,
            MUTED,
            WEIGHT_REGULAR,
        )

        lecture_ar = ar(
            "المحاضرة 1-1",
            27,
            ACCENT,
            WEIGHT_REGULAR,
        )
        lecture_en = en(
            "Lecture 1-1",
            25,
            ACCENT,
            WEIGHT_REGULAR,
        )

        title_ar = ar(
            "المصفوفة",
            58,
            WHITE,
            WEIGHT_BOLD,
        )
        title_en = en(
            "Matrix",
            54,
            WHITE,
            WEIGHT_BOLD,
        )

        course_ar = ar(
            "رياضة 3 | GS203",
            31,
            WHITE,
            WEIGHT_REGULAR,
        )

        instructor_ar = ar(
            "م. محمد كميل",
            29,
            MUTED,
            WEIGHT_REGULAR,
        )

        # ============================================================
        # INTRO LAYOUT
        # ============================================================
        # Chapter: Arabic only, centered.
        chapter_ar.move_to([0, 2.25, 0])

        # Lecture number and title stay close and form the bilingual side-by-side block.
        lecture_y = 0.90
        title_y = 0.08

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
            gap=0.32,
        )

        lecture_ar_target = lecture_ar.get_center().copy()
        lecture_en_target = lecture_en.get_center().copy()
        title_ar_target = title_ar.get_center().copy()
        title_en_target = title_en.get_center().copy()

        # Arabic-only course and instructor remain centered.
        course_ar.move_to([0, -1.38, 0])
        instructor_ar.move_to([0, -2.02, 0])

        # Vertical seam spans only the lecture/title bilingual block.
        seam = Line(
            [0, -0.48, 0],
            [0, 1.38, 0],
            color=MUTED,
            stroke_width=1.0,
        ).set_opacity(0.16)

        # ============================================================
        # INTRO ANIMATION
        # ============================================================
        self.play(
            FadeIn(chapter_ar),
            run_time=0.55,
        )

        start_from_center(lecture_ar, "ar", lecture_y)
        start_from_center(lecture_en, "en", lecture_y)
        start_from_center(title_ar, "ar", title_y)
        start_from_center(title_en, "en", title_y)

        # Both bilingual rows emerge together from the center.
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

        # ============================================================
        # SAME INTRO TEXT -> OLD HEADER DESIGN
        #
        # The same source text objects move into the established course header.
        # No ReplacementTransform and no duplicated header text.
        # ============================================================
        divider = Line(
            [-6.65, 2.80, 0],
            [6.65, 2.80, 0],
            stroke_width=0.9,
            color=MUTED,
        ).set_opacity(0.16)

        # RIGHT: chapter line.
        chapter_target = chapter_ar.copy().scale(0.72)
        chapter_target.to_corner(UR, buff=0.45)
        chapter_target.set_y(3.42)

        # RIGHT: lecture identifier + title on the second line.
        lecture_target = lecture_ar.copy().scale(0.72)
        title_target = title_ar.copy().scale(0.34)
        dash_target = en("—", 18, MUTED, WEIGHT_REGULAR)

        right_second_line = VGroup(
            title_target,
            dash_target,
            lecture_target,
        ).arrange(RIGHT, buff=0.16)
        right_second_line.to_edge(RIGHT, buff=0.45)
        right_second_line.set_y(3.08)

        # LEFT: course identity + instructor.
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
            title_ar.animate.scale(0.34).move_to(title_target),
            course_ar.animate.scale(0.55).move_to(course_target),
            instructor_ar.animate.scale(0.58).move_to(instructor_target),
            dash_target.animate.set_opacity(1),
            Create(divider),
            run_time=1.15,
        )

        # Repackage the already-visible source objects as one persistent header
        # so clean() preserves them throughout the remainder of the lecture.
        right_header = VGroup(
            chapter_ar,
            VGroup(title_ar, dash_target, lecture_ar),
        )
        left_header = VGroup(course_ar, instructor_ar)
        self.header = VGroup(left_header, right_header, divider).set_z_index(20)

        # Make the header the top-level scene object, matching the existing
        # clean()/header persistence architecture used by the full lecture.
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
    # PART C — All definition clauses, including exact index ranges.
    # ============================================================
    def matrix_definition(self):
        self.definition(
            "تعريف المصفوفة"
        )

        # --------------------------------------------------------
        # RIGHT: definition block — preserved from the attached
        # revision because this is the approved visual version.
        # --------------------------------------------------------

        definition = full_definition_paragraph()

        definition.to_edge(RIGHT, buff=0.68)
        definition.next_to(
            self.heading,
            DOWN,
            buff=0.34,
            aligned_edge=RIGHT,
        )

        self.play(
            FadeIn(
                definition,
                shift=LEFT * 0.04,
            ),
            run_time=0.70,
        )

        self.stop(
            "D01_definition_only"
        )

        # --------------------------------------------------------
        # LEFT: compact notation + expanded generic matrix.
        # The compact notation is split only at i and j so those
        # two indices can be emphasized later.
        # --------------------------------------------------------

        compact = MathTex(
            r"A=[a_{",
            "i",
            "j",
            r"}]_{m\times n}",
            font_size=44,
            color=WHITE,
        )

        compact.move_to([
            -3.40,
            1.56,
            0,
        ])

        self.play(
            Write(compact),
            run_time=0.65,
        )

        generic = matrix(
            [
                [
                    r"a_{11}",
                    r"a_{12}",
                    r"\cdots",
                    r"a_{1n}",
                ],
                [
                    r"a_{21}",
                    r"a_{22}",
                    r"\cdots",
                    r"a_{2n}",
                ],
                [
                    r"\vdots",
                    r"\vdots",
                    r"\ddots",
                    r"\vdots",
                ],
                [
                    r"a_{m1}",
                    r"a_{m2}",
                    r"\cdots",
                    r"a_{mn}",
                ],
            ],
            x=-3.40,
            # Lower than the previous revision so the expanded
            # matrix never crowds the compact m×n notation.
            y=-0.50,
            size=31,
            h_buff=0.38,
            v_buff=0.26,
        )

        self.play(
            TransformFromCopy(
                compact,
                generic,
            ),
            run_time=0.82,
        )
        self.add(generic)
        self.teaching_pause("D02_matrix_visible")

        # --------------------------------------------------------
        # Row/column numbering replaces the old standalone m/n.
        #
        # Columns: 1, 2, ..., n above the matrix
        # Rows:    1, 2, ..., m beside the matrix
        # --------------------------------------------------------

        col_index_tex = [
            "1",
            "2",
            r"\cdots",
            "n",
        ]

        row_index_tex = [
            "1",
            "2",
            r"\vdots",
            "m",
        ]

        col_indices = VGroup()
        for j, label in enumerate(col_index_tex):
            mob = math(
                label,
                25,
                ACCENT,
            )
            mob.move_to([
                generic.col(j).get_center()[0],
                generic.brackets.get_top()[1] + 0.28,
                0,
            ])
            col_indices.add(mob)

        row_indices = VGroup()
        for i, label in enumerate(row_index_tex):
            mob = math(
                label,
                25,
                WARM,
            )
            mob.move_to([
                generic.brackets.get_left()[0] - 0.31,
                generic.row(i).get_center()[1],
                0,
            ])
            row_indices.add(mob)

        row_boxes = VGroup(
            *[
                uniform_row_box(
                    generic,
                    i,
                    WARM,
                )
                for i in range(
                    generic.nrows
                )
            ]
        )

        col_boxes = VGroup(
            *[
                uniform_col_box(
                    generic,
                    j,
                    ACCENT,
                )
                for j in range(
                    generic.ncols
                )
            ]
        )

        order = math(
            r"m\times n",
            38,
            WHITE,
        ).next_to(
            generic,
            DOWN,
            buff=0.35,
        )

        self.play(
            LaggedStart(*[Create(box) for box in row_boxes], lag_ratio=0.08),
            LaggedStart(*[FadeIn(label) for label in row_indices], lag_ratio=0.08),
            run_time=0.68,
        )
        self.teaching_pause("D02_rows")
        self.play(
            FadeOut(row_boxes),
            LaggedStart(*[Create(box) for box in col_boxes], lag_ratio=0.08),
            LaggedStart(*[FadeIn(label) for label in col_indices], lag_ratio=0.08),
            run_time=0.68,
        )
        self.teaching_pause("D02_columns")
        self.play(FadeOut(col_boxes), FadeIn(order), run_time=0.32)

        self.stop(
            "D02_dimensions"
        )
        self.teaching_loop(VGroup(row_indices, col_indices), "D02_axis_numbers", COEFFICIENT)

        # --------------------------------------------------------
        # Elements / entries.
        # --------------------------------------------------------

        entries_label = ar(
            "عناصر (مداخل) المصفوفة",
            25,
            COEFFICIENT,
            WEIGHT_BOLD,
        )
        entries_label.move_to([
            -3.40,
            -2.38,
            0,
        ])

        self.play(
            FadeOut(order),
            FadeOut(row_indices),
            FadeOut(col_indices),
            generic.entries.animate.set_color(
                COEFFICIENT
            ),
            FadeIn(entries_label),
            run_time=0.55,
        )

        self.play(
            Indicate(
                generic.entries,
                color=COEFFICIENT,
                scale_factor=1.02,
            ),
            run_time=0.60,
        )

        self.stop(
            "D03_entries"
        )

        self.play(
            generic.entries.animate.set_color(
                WHITE
            ),
            FadeOut(entries_label),
            run_time=0.30,
        )

        # --------------------------------------------------------
        # Indexing.
        #
        # Keep the compact expression visible because the focus is
        # now explicitly on i and j in a_ij.
        # Start with a22, then repeat the same row/column intersection
        # idea on five deterministic random entries.
        # --------------------------------------------------------

        ij_legend = VGroup(
            VGroup(
                math(
                    "i",
                    30,
                    WARM,
                ),
                ar(
                    "رقم الصف",
                    22,
                    WHITE,
                ),
            ).arrange(
                RIGHT,
                buff=0.15,
            ),
            VGroup(
                math(
                    "j",
                    30,
                    ACCENT,
                ),
                ar(
                    "رقم العمود",
                    22,
                    WHITE,
                ),
            ).arrange(
                RIGHT,
                buff=0.15,
            ),
        ).arrange(
            RIGHT,
            buff=0.62,
        )

        ij_legend.move_to([
            -3.40,
            1.08,
            0,
        ])

        self.play(
            compact.animate.move_to([
                -3.40,
                1.75,
                0,
            ]),
            compact[1].animate.set_color(
                WARM
            ),
            compact[2].animate.set_color(
                ACCENT
            ),
            FadeIn(ij_legend),
            run_time=0.48,
        )

        self.play(
            Indicate(
                compact[1],
                color=WARM,
                scale_factor=1.30,
            ),
            Indicate(
                compact[2],
                color=ACCENT,
                scale_factor=1.30,
            ),
            run_time=0.72,
        )

        row_names = {
            0: "1",
            1: "2",
            3: "m",
        }
        col_names = {
            0: "1",
            1: "2",
            3: "n",
        }

        valid_coords = [
            (r, c)
            for r in (0, 1, 3)
            for c in (0, 1, 3)
            if (r, c) != (1, 1)
        ]

        rng = random.Random(203)
        extra_coords = rng.sample(
            valid_coords,
            5,
        )

        index_cases = [
            (1, 1),
            *extra_coords,
        ]

        current_row_box = None
        current_col_box = None
        current_entry_box = None
        current_formula = None
        current_coord = None

        for case_number, (r, c) in enumerate(
            index_cases
        ):
            new_row_box = uniform_row_box(
                generic,
                r,
                WARM,
            )

            new_col_box = uniform_col_box(
                generic,
                c,
                ACCENT,
            )

            new_entry_box = SurroundingRectangle(
                generic.cell(r, c),
                color=COEFFICIENT,
                stroke_width=2.0,
                buff=0.06,
            )

            entry_tex = generic.values[r][c]
            i_tex = row_names[r]
            j_tex = col_names[c]

            new_formula = math(
                rf"{entry_tex}:\qquad i={i_tex},\quad j={j_tex}",
                31,
                WHITE,
            )
            new_formula.next_to(
                generic,
                DOWN,
                buff=0.34,
            )

            if case_number == 0:
                self.play(
                    Create(new_row_box),
                    Create(new_col_box),
                    Create(new_entry_box),
                    generic.cell(
                        r,
                        c,
                    ).animate.set_color(
                        COEFFICIENT
                    ),
                    FadeIn(new_formula),
                    run_time=0.62,
                )
            else:
                prev_r, prev_c = current_coord

                self.play(
                    ReplacementTransform(
                        current_row_box,
                        new_row_box,
                    ),
                    ReplacementTransform(
                        current_col_box,
                        new_col_box,
                    ),
                    ReplacementTransform(
                        current_entry_box,
                        new_entry_box,
                    ),
                    ReplacementTransform(
                        current_formula,
                        new_formula,
                    ),
                    generic.cell(
                        prev_r,
                        prev_c,
                    ).animate.set_color(
                        WHITE
                    ),
                    generic.cell(
                        r,
                        c,
                    ).animate.set_color(
                        COEFFICIENT
                    ),
                    run_time=0.52,
                )

            current_row_box = new_row_box
            current_col_box = new_col_box
            current_entry_box = new_entry_box
            current_formula = new_formula
            current_coord = (
                r,
                c,
            )

            self.wait(0.18)
            self.teaching_pause(f"D04_index_{i_tex}_{j_tex}")

        self.stop(
            "D04_index_sequence"
        )

        # --------------------------------------------------------
        # Element types — larger structured cards that make better
        # use of the whole left content region.
        # --------------------------------------------------------

        last_r, last_c = current_coord

        self.play(
            compact[1].animate.set_color(
                WHITE
            ),
            compact[2].animate.set_color(
                WHITE
            ),
            generic.cell(
                last_r,
                last_c,
            ).animate.set_color(
                WHITE
            ),
            FadeOut(ij_legend),
            FadeOut(current_row_box),
            FadeOut(current_col_box),
            FadeOut(current_entry_box),
            FadeOut(current_formula),
            FadeOut(generic),
            FadeOut(compact),
            run_time=0.48,
        )

        types_title = ar(
            "عناصر المصفوفة قد تكون:",
            26,
            WHITE,
            WEIGHT_BOLD,
        )
        types_title.move_to([
            -3.40,
            1.74,
            0,
        ])

        card_specs = [
            (
                0.70,
                "أعداد حقيقية",
                r"3,\ -1,\ \pi",
                34,
            ),
            (
                -0.48,
                "أعداد مركبة",
                r"2+3i,\quad 4-2i",
                34,
            ),
            (
                -1.66,
                "دوال رياضية",
                r"\cos\theta,\ \sin\theta,\ \frac{\partial f}{\partial x}",
                30,
            ),
        ]

        type_cards = VGroup()

        for y, label_text, example_tex, example_size in card_specs:
            card = RoundedRectangle(
                width=5.62,
                height=0.92,
                corner_radius=0.12,
                stroke_width=1.25,
                color=MUTED,
            )
            card.set_stroke(
                opacity=0.28
            )
            card.set_fill(
                WHITE,
                opacity=0.015,
            )
            card.move_to([
                -3.40,
                y,
                0,
            ])

            label = ar(
                label_text,
                25,
                ACCENT,
                WEIGHT_BOLD,
            )
            label.move_to([
                -1.90,
                y,
                0,
            ])

            example = math(
                example_tex,
                example_size,
                WHITE,
            )
            example.move_to([
                -4.43,
                y,
                0,
            ])

            divider = Line(
                [-3.02, y - 0.29, 0],
                [-3.02, y + 0.29, 0],
                stroke_width=1.0,
                color=MUTED,
            ).set_opacity(
                0.18
            )

            type_cards.add(
                VGroup(
                    card,
                    label,
                    divider,
                    example,
                )
            )

        self.play(
            FadeIn(types_title),
            LaggedStart(
                *[
                    FadeIn(
                        card,
                        shift=UP * 0.05,
                    )
                    for card in type_cards
                ],
                lag_ratio=0.15,
            ),
            run_time=0.95,
        )

        self.stop(
            "D05_element_types"
        )

        self.play(
            FadeOut(definition),
            FadeOut(types_title),
            FadeOut(type_cards),
            run_time=0.45,
        )

    # ============================================================
    # PART 2 — EXAMPLE 1
    # ============================================================

    def example_one(self):
        self.example(
            1,
            "نوع المصفوفة"
        )

        cue = ar(
            "عدد الصفوف × عدد الأعمدة",
            26,
            MUTED,
            WEIGHT_REGULAR,
        )

        cue.move_to([
            0,
            1.66,
            0,
        ])

        self.play(
            FadeIn(cue),
            run_time=0.30,
        )

        gallery = [
            {
                "values": [
                    [3, 1],
                    [-1, 0],
                    [5, 4],
                ],
                "rows": "3",
                "cols": "2",
                "size": 41,
                "h_buff": 0.44,
                "v_buff": 0.31,
            },
            {
                "values": [
                    [1, 0],
                    [0, r"\tfrac12"],
                ],
                "rows": "2",
                "cols": "2",
                "size": 41,
                "h_buff": 0.44,
                "v_buff": 0.32,
            },
            {
                "values": [
                    [0, 1, 0, 1],
                    [1, 0, 1, 0],
                    [0, 1, 0, 1],
                    [1, 0, 1, 0],
                ],
                "rows": "4",
                "cols": "4",
                "size": 33,
                "h_buff": 0.30,
                "v_buff": 0.24,
            },
            {
                "values": [[3]],
                "rows": "1",
                "cols": "1",
                "size": 43,
                "h_buff": 0.42,
                "v_buff": 0.30,
            },
            {
                "values": [
                    [r"\pi", 0, 0],
                    [r"-\tfrac14", "e", 0],
                    [r"\sqrt2", 3, 1],
                ],
                "rows": "3",
                "cols": "3",
                "size": 36,
                "h_buff": 0.34,
                "v_buff": 0.27,
            },
            {
                "values": [
                    ["2+3i", 5],
                    [-4, "2-3i"],
                ],
                "rows": "2",
                "cols": "2",
                "size": 37,
                "h_buff": 0.34,
                "v_buff": 0.30,
            },
            {
                "values": [
                    [
                        r"\cos\theta",
                        r"-\sin\theta",
                        0,
                    ],
                    [
                        r"\sin\theta",
                        r"\cos\theta",
                        0,
                    ],
                    [0, 0, 1],
                ],
                "rows": "3",
                "cols": "3",
                "size": 31,
                "h_buff": 0.27,
                "v_buff": 0.25,
            },
            {
                "values": [
                    [1],
                    [-3],
                    [1],
                ],
                "rows": "3",
                "cols": "1",
                "size": 41,
                "h_buff": 0.37,
                "v_buff": 0.29,
            },
            {
                "values": [
                    [
                        r"\tfrac{\partial f_1}{\partial x_1}",
                        r"\cdots",
                        r"\tfrac{\partial f_1}{\partial x_n}",
                    ],
                    [
                        r"\vdots",
                        r"\ddots",
                        r"\vdots",
                    ],
                    [
                        r"\tfrac{\partial f_m}{\partial x_1}",
                        r"\cdots",
                        r"\tfrac{\partial f_m}{\partial x_n}",
                    ],
                ],
                "rows": "m",
                "cols": "n",
                "size": 25,
                "h_buff": 0.21,
                "v_buff": 0.21,
            },
        ]

        batches = [
            gallery[0:3],
            gallery[3:6],
            gallery[6:9],
        ]

        # In each 3-matrix page:
        # first  -> left
        # second -> right
        # third  -> center
        #
        # This keeps the center free until the last matrix of the batch.
        batch_slots = [
            [-4.25, -1.02, 0],
            [ 4.25, -1.02, 0],
            [ 0.00, -1.02, 0],
        ]

        def make_matrix_card(item, x=0.0, y=-0.28):
            m = matrix(
                item["values"],
                x=x,
                y=y,
                size=item["size"],
                h_buff=item["h_buff"],
                v_buff=item["v_buff"],
            )

            max_matrix_width = 4.20
            max_matrix_height = 3.10

            if m.width > max_matrix_width:
                m.scale_to_fit_width(max_matrix_width)

            if m.height > max_matrix_height:
                m.scale_to_fit_height(max_matrix_height)

            row_count = math(
                item["rows"],
                41,
                WARM,
            )
            times = math(
                r"\times",
                37,
                WHITE,
            )
            col_count = math(
                item["cols"],
                41,
                ACCENT,
            )

            order_group = VGroup(
                row_count,
                times,
                col_count,
            ).arrange(
                RIGHT,
                buff=0.14,
            )
            order_group.next_to(
                m,
                DOWN,
                buff=0.30,
            )
            return m, row_count, times, col_count, order_group

        for batch_index, batch in enumerate(batches):
            current_batch_groups = []

            for local_index, item in enumerate(batch):
                m, row_count, times, col_count, order_group = make_matrix_card(item)

                self.play(
                    FadeIn(
                        m,
                        scale=0.97,
                    ),
                    run_time=0.34,
                )

                self.teaching_pause(f"E1_matrix_{batch_index+1}_{local_index+1}_visible")
                row_boxes = VGroup(
                    *[
                        uniform_row_box(
                            m,
                            i,
                            WARM,
                        )
                        for i in range(m.nrows)
                    ]
                )

                self.play(
                    LaggedStart(
                        *[Create(box) for box in row_boxes],
                        lag_ratio=0.08,
                    ),
                    run_time=0.48,
                )

                self.play(
                    FadeIn(row_count),
                    run_time=0.22,
                )

                col_boxes = VGroup(
                    *[
                        uniform_col_box(
                            m,
                            j,
                            ACCENT,
                        )
                        for j in range(m.ncols)
                    ]
                )

                self.play(
                    FadeOut(row_boxes),
                    LaggedStart(
                        *[Create(box) for box in col_boxes],
                        lag_ratio=0.08,
                    ),
                    run_time=0.48,
                )

                self.play(
                    FadeIn(times),
                    FadeIn(col_count),
                    run_time=0.24,
                )

                self.play(
                    FadeOut(col_boxes),
                    run_time=0.18,
                )

                self.stop(
                    f"E1_batch_{batch_index + 1}_matrix_{local_index + 1}"
                )

                completed = VGroup(m, order_group)
                target = completed.copy()

                # No scaling here.
                # The finished matrix simply slides horizontally
                # to its final position within the 3-matrix page.
                target.move_to(batch_slots[local_index])

                self.play(
                    Transform(completed, target),
                    run_time=0.48,
                    rate_func=smooth,
                )

                current_batch_groups.append(completed)

            self.stop(f"E1_batch_{batch_index + 1}_complete")

            if batch_index < len(batches) - 1:
                self.play(
                    *[
                        FadeOut(group)
                        for group in current_batch_groups
                    ],
                    run_time=0.42,
                )
            else:
                self.play(
                    *[
                        FadeOut(group)
                        for group in current_batch_groups
                    ],
                    run_time=0.34,
                )

        # Final gallery — all matrices on one page.
        final_cards = []
        grid_positions = [
            [-4.35, 0.45, 0],
            [ 0.00, 0.45, 0],
            [ 4.35, 0.45, 0],
            [-4.35,-1.05, 0],
            [ 0.00,-1.05, 0],
            [ 4.35,-1.05, 0],
            [-4.35,-2.55, 0],
            [ 0.00,-2.55, 0],
            [ 4.35,-2.55, 0],
        ]

        for item, pos in zip(gallery, grid_positions):
            m, row_count, times, col_count, order_group = make_matrix_card(item, x=0, y=0)
            card = VGroup(m, order_group)
            card.scale(0.56)
            if card.width > 3.05:
                card.scale_to_fit_width(3.05)
            if card.height > 1.35:
                card.scale_to_fit_height(1.35)
            card.move_to(pos)
            final_cards.append(card)

        final_gallery = VGroup(*final_cards)

        self.play(
            LaggedStart(
                *[
                    FadeIn(card, shift=UP * 0.04)
                    for card in final_gallery
                ],
                lag_ratio=0.08,
            ),
            run_time=1.10,
        )

        self.stop(
            "E1_complete"
        )
        # Example 1 ends here. Example 2 is invoked as its own section
        # from construct(), so section rendering and future slide control
        # remain clean and independent.

    def rule_matrix_example(self):
        """
        Example 2 — build matrices from entry rules.

        Visual rules used here:
        - one unified mathematical font size for the question, matrix,
          conditions and substituted values;
        - no standalone a_ij / b_ij token above the matrix;
        - the question formula and its matrix stay side-by-side and
          vertically aligned;
        - A is demonstrated entry-by-entry;
        - B fills all entries satisfying the same condition together.
        """
        self.clean()
        self.example(
            2,
            "بناء المصفوفة من قاعدة المداخل"
        )

        FORMULA_SIZE = 34
        MATRIX_SIZE = 34

        def build_rule_panel(
            matrix_name,
            entry_letter,
            order_tex,
            cases,
            center,
        ):
            prefix = math(
                rf"{matrix_name}=[{entry_letter}_{{ij}}]_{{{order_tex}}},"
                rf"\qquad {entry_letter}_{{ij}}=",
                FORMULA_SIZE,
                WHITE,
            )

            case_rows = VGroup()
            for value_tex, condition_tex in cases:
                value = math(
                    value_tex,
                    FORMULA_SIZE,
                    WHITE,
                )
                condition = math(
                    condition_tex,
                    FORMULA_SIZE,
                    WHITE,
                )
                row = VGroup(
                    value,
                    condition,
                ).arrange(
                    RIGHT,
                    buff=0.34,
                )
                case_rows.add(row)

            case_rows.arrange(
                DOWN,
                aligned_edge=LEFT,
                buff=0.14,
            )

            brace = Brace(
                case_rows,
                LEFT,
                buff=0.07,
            ).set_color(MUTED)

            prefix.next_to(
                brace,
                LEFT,
                buff=0.14,
            )

            panel = VGroup(
                prefix,
                brace,
                case_rows,
            )
            panel.move_to(center)

            return panel, case_rows

        # ==========================================================
        # A — every entry is handled individually.
        # ==========================================================
        A_values = [
            [3, 0],
            [0, 3],
        ]

        A_center_y = -0.16

        A_panel, A_cases = build_rule_panel(
            "A",
            "a",
            r"2\times2",
            [
                ("3", r"i=j"),
                ("0", r"i\ne j"),
            ],
            [-3.20, A_center_y, 0],
        )

        A = matrix(
            [
                [r"a_{11}", r"a_{12}"],
                [r"a_{21}", r"a_{22}"],
            ],
            x=3.20,
            y=A_center_y,
            size=MATRIX_SIZE,
            h_buff=0.50,
            v_buff=0.38,
        )

        A_name = math(
            "A=",
            FORMULA_SIZE,
            WHITE,
        ).next_to(
            A,
            LEFT,
            buff=0.24,
        )

        # The question formula and the general matrix appear together,
        # on the same horizontal level.
        self.play(
            FadeIn(A_panel),
            FadeIn(A_name),
            FadeIn(A.entries),
            Create(A.brackets),
            run_time=0.72,
        )
        self.add(A)

        self.stop(
            "E2_A_general"
        )

        A_guides = None
        A_state = None

        for i, j in [
            (0, 0),
            (0, 1),
            (1, 0),
            (1, 1),
        ]:
            condition_tex = (
                r"i=j"
                if i == j
                else r"i\ne j"
            )
            case_idx = (
                0
                if i == j
                else 1
            )

            # i and j are shown directly as their numeric indices;
            # no separate a_ij token is displayed.
            new_state = MathTex(
                rf"i={i+1}",
                r"\qquad",
                rf"j={j+1}",
                r"\qquad\Longrightarrow\qquad",
                condition_tex,
                font_size=FORMULA_SIZE,
                color=WHITE,
            )
            new_state[0].set_color(WARM)
            new_state[2].set_color(ACCENT)
            new_state.move_to([
                3.20,
                1.10,
                0,
            ])

            if A_state is None:
                A_state = new_state
                self.play(
                    FadeIn(A_state),
                    run_time=0.28,
                )
            else:
                self.play(
                    Transform(
                        A_state,
                        new_state,
                    ),
                    run_time=0.42,
                    rate_func=smooth,
                )

            self.play(
                Indicate(
                    A_state[0],
                    color=WARM,
                    scale_factor=1.18,
                ),
                Indicate(
                    A_state[2],
                    color=ACCENT,
                    scale_factor=1.18,
                ),
                run_time=0.42,
            )

            A_guides = self.slide_locate(
                A,
                i,
                j,
                guides=A_guides,
                pulse=False,
            )

            active_case = A_cases[case_idx]
            rule_focus = SurroundingRectangle(
                active_case,
                color=ACCENT,
                stroke_width=1.7,
                buff=0.08,
            )

            self.play(
                active_case[0].animate.set_color(
                    COEFFICIENT
                ),
                active_case[1].animate.set_color(
                    ACCENT
                ),
                Create(rule_focus),
                run_time=0.34,
            )

            self.play(
                Indicate(
                    A.cell(i, j),
                    color=COEFFICIENT,
                    scale_factor=1.08,
                ),
                Indicate(
                    active_case,
                    color=ACCENT,
                    scale_factor=1.06,
                ),
                run_time=0.46,
            )

            numeric = math(
                str(A_values[i][j]),
                MATRIX_SIZE,
                COEFFICIENT,
            ).move_to(
                A.cell(i, j)
            )

            self.play(
                Transform(
                    A.cell(i, j),
                    numeric,
                ),
                run_time=0.46,
            )

            self.play(
                A.cell(i, j).animate.set_color(
                    WHITE
                ),
                active_case[0].animate.set_color(
                    WHITE
                ),
                active_case[1].animate.set_color(
                    WHITE
                ),
                FadeOut(rule_focus),
                run_time=0.22,
            )

            self.wait(0.10)
            self.teaching_pause(f"E2_A_entry_{i+1}{j+1}")

        if A_guides is not None:
            self.play(
                FadeOut(A_guides),
                FadeOut(A_state),
                run_time=0.32,
            )

        self.stop(
            "E2_A_result"
        )

        # ----------------------------------------------------------
        # Raise the completed first part.  No scaling.
        # ----------------------------------------------------------
        A_block = VGroup(
            A_panel,
            A_name,
            A,
        )

        self.play(
            A_block.animate.shift(
                UP * 1.22
            ),
            run_time=0.62,
            rate_func=smooth,
        )

        # ==========================================================
        # B — same unified sizes and same side-by-side layout.
        # ==========================================================
        B_values = [
            [0, 5, 5],
            [-1, 0, 5],
            [-1, -1, 0],
        ]

        B_center_y = -1.55

        B_panel, B_cases = build_rule_panel(
            "B",
            "b",
            r"3\times3",
            [
                ("5", r"i<j"),
                ("0", r"i=j"),
                ("-1", r"i>j"),
            ],
            [-3.20, B_center_y, 0],
        )

        B = matrix(
            [
                [r"b_{11}", r"b_{12}", r"b_{13}"],
                [r"b_{21}", r"b_{22}", r"b_{23}"],
                [r"b_{31}", r"b_{32}", r"b_{33}"],
            ],
            x=3.20,
            y=B_center_y,
            size=MATRIX_SIZE,
            h_buff=0.38,
            v_buff=0.28,
        )

        B_name = math(
            "B=",
            FORMULA_SIZE,
            WHITE,
        ).next_to(
            B,
            LEFT,
            buff=0.24,
        )

        self.play(
            FadeIn(B_panel),
            FadeIn(B_name),
            FadeIn(B.entries),
            Create(B.brackets),
            run_time=0.76,
        )
        self.add(B)

        self.stop(
            "E2_B_general"
        )

        B_groups = [
            (
                r"i<j",
                [
                    (0, 1),
                    (0, 2),
                    (1, 2),
                ],
                0,
            ),
            (
                r"i=j",
                [
                    (0, 0),
                    (1, 1),
                    (2, 2),
                ],
                1,
            ),
            (
                r"i>j",
                [
                    (1, 0),
                    (2, 0),
                    (2, 1),
                ],
                2,
            ),
        ]

        B_state = None

        for condition_tex, coords, case_idx in B_groups:
            new_state = math(
                condition_tex,
                FORMULA_SIZE,
                WHITE,
            )
            new_state.move_to([
                3.20,
                -0.38,
                0,
            ])

            if B_state is None:
                B_state = new_state
                self.play(
                    FadeIn(B_state),
                    run_time=0.26,
                )
            else:
                self.play(
                    Transform(
                        B_state,
                        new_state,
                    ),
                    run_time=0.40,
                    rate_func=smooth,
                )

            self.play(
                Indicate(
                    B_state,
                    color=ACCENT,
                    scale_factor=1.14,
                ),
                run_time=0.38,
            )

            active_case = B_cases[case_idx]
            rule_focus = SurroundingRectangle(
                active_case,
                color=ACCENT,
                stroke_width=1.7,
                buff=0.08,
            )

            cell_focus = VGroup(
                *[
                    SurroundingRectangle(
                        B.cell(i, j),
                        color=COEFFICIENT,
                        stroke_width=1.8,
                        buff=0.055,
                    )
                    for i, j in coords
                ]
            )

            self.play(
                active_case[0].animate.set_color(
                    COEFFICIENT
                ),
                active_case[1].animate.set_color(
                    ACCENT
                ),
                Create(rule_focus),
                LaggedStart(
                    *[
                        Create(box)
                        for box in cell_focus
                    ],
                    lag_ratio=0.08,
                ),
                run_time=0.50,
            )

            self.teaching_pause(f"E2_B_case_{case_idx+1}_condition")
            targets = [
                math(
                    str(B_values[i][j]),
                    MATRIX_SIZE,
                    COEFFICIENT,
                ).move_to(
                    B.cell(i, j)
                )
                for i, j in coords
            ]

            self.play(
                *[
                    Transform(
                        B.cell(i, j),
                        target,
                    )
                    for (i, j), target in zip(
                        coords,
                        targets,
                    )
                ],
                run_time=0.56,
            )

            self.play(
                *[
                    B.cell(i, j).animate.set_color(
                        WHITE
                    )
                    for i, j in coords
                ],
                active_case[0].animate.set_color(
                    WHITE
                ),
                active_case[1].animate.set_color(
                    WHITE
                ),
                FadeOut(rule_focus),
                FadeOut(cell_focus),
                run_time=0.26,
            )

            self.wait(0.12)
            self.teaching_pause(f"E2_B_case_{case_idx+1}_values")

        if B_state is not None:
            self.play(
                FadeOut(B_state),
                run_time=0.24,
            )

        self.stop(
            "E2_complete"
        )

    # ============================================================
    # PART E — EXAMPLE 3: exhaustive six-entry indexing.
    # ============================================================

    def indexing(self):
        self.clean()
        self.example(
            3,
            "فهرسة عناصر المصفوفة"
        )

        MATH_SIZE = 40

        m = matrix(
            [
                [2, -1, 4],
                [0, 3, 5],
            ],
            x=-3.20,
            y=-0.38,
            size=MATH_SIZE,
            h_buff=0.58,
            v_buff=0.42,
        )
        name = math(
            "A=",
            MATH_SIZE,
            WHITE,
        ).next_to(
            m,
            LEFT,
            buff=0.30,
        )

        # Matrix first.
        self.show(
            m,
            name,
            time=0.45,
        )
        self.stop(
            "E3_matrix"
        )

        # Row/column numbering appears only after the matrix.
        row_markers, col_markers = self.matrix_axis_indices(
            m,
            size=28,
        )

        self.play(
            LaggedStart(
                *[
                    FadeIn(
                        marker,
                        shift=RIGHT * 0.05,
                    )
                    for marker in row_markers
                ],
                lag_ratio=0.10,
            ),
            run_time=0.42,
        )
        self.play(
            LaggedStart(
                *[
                    FadeIn(
                        marker,
                        shift=DOWN * 0.05,
                    )
                    for marker in col_markers
                ],
                lag_ratio=0.10,
            ),
            run_time=0.42,
        )

        self.stop(
            "E3_numbering"
        )

        answer_positions = [
            [1.75, 0.72, 0],
            [4.55, 0.72, 0],
            [1.75, -0.38, 0],
            [4.55, -0.38, 0],
            [1.75, -1.48, 0],
            [4.55, -1.48, 0],
        ]

        guides = None
        answers = VGroup()

        for k, (i, j) in enumerate([
            (0, 0),
            (0, 1),
            (0, 2),
            (1, 0),
            (1, 1),
            (1, 2),
        ]):
            guides = self.slide_locate(
                m,
                i,
                j,
                guides=guides,
                pulse=True,
            )

            # One MathTex object means the element name, equality sign,
            # and copied value share the exact same font size/baseline.
            answer_eq = MathTex(
                rf"a_{{{i+1}{j+1}}}",
                "=",
                m.values[i][j],
                font_size=MATH_SIZE,
                color=WHITE,
            )
            answer_eq.arrange(
                RIGHT,
                buff=0.12,
            )

            # All three parts use the exact same font size.
            # Numerals sit visually a little lower than indexed symbols,
            # so raise only the value by a tiny optical correction.
            answer_eq[2].shift(
                UP * 0.055
            )

            answer_eq.move_to(
                answer_positions[k]
            )

            card = RoundedRectangle(
                width=max(
                    2.20,
                    answer_eq.width + 0.42,
                ),
                height=0.78,
                corner_radius=0.10,
                stroke_width=1.25,
                color=ACCENT,
            )
            card.set_stroke(
                opacity=0.42
            )
            card.set_fill(
                WHITE,
                opacity=0.015,
            )
            card.move_to(
                answer_eq
            )

            answer_card = VGroup(
                card,
                answer_eq,
            )

            self.play(
                FadeIn(card),
                FadeIn(answer_eq[0]),
                FadeIn(answer_eq[1]),
                TransformFromCopy(
                    m.cell(i, j),
                    answer_eq[2],
                ),
                run_time=0.46,
            )

            self.add(
                answer_eq[2]
            )
            answers.add(
                answer_card
            )

            self.wait(0.10)
            self.teaching_pause(f"E3_entry_{i+1}{j+1}")

        if guides is not None:
            self.play(
                FadeOut(guides),
                run_time=0.28,
            )

        self.stop(
            "E3_all_entries"
        )

    def application_one(self):
        self.clean()
        self.application(2)

        MATH_SIZE = 40

        question_ar = at(
            ar(
                "أوجد نوع المصفوفة وحدد العناصر",
                28,
                WHITE,
                WEIGHT_REGULAR,
            ),
            0,
            1.68,
        )

        targets = at(
            math(
                r"b_{12},\ b_{31},\ b_{23}",
                MATH_SIZE,
                WHITE,
            ),
            0,
            0.88,
        )

        m = matrix(
            [
                [1, 4, -2],
                [3, 0, 7],
                [5, 8, 6],
            ],
            y=-0.90,
            size=MATH_SIZE,
            v_buff=0.38,
        )

        name = math(
            "B=",
            MATH_SIZE,
            WHITE,
        ).next_to(
            m,
            LEFT,
            buff=0.28,
        )

        self.show(
            question_ar,
            targets,
            m,
            name,
        )

        self.stop(
            "A2_question",
            "student attempt",
        )

        # ==========================================================
        # One continuous 3-second progress ring.
        # No label and no repeated full rotations.
        # ==========================================================
        timer_center = np.array([
            4.90,
            0.02,
            0.0,
        ])

        timer_track = Circle(
            radius=0.68,
            color=ACCENT,
            stroke_width=2.4,
        )
        timer_track.set_stroke(
            opacity=0.72
        )
        timer_track.move_to(
            timer_center
        )

        timer_num = math(
            "3",
            52,
            WHITE,
        ).move_to(
            timer_center
        )

        self.play(
            FadeIn(timer_track),
            FadeIn(timer_num),
            run_time=0.20,
        )

        # Clean countdown only: static circle + changing number.
        # No rotating/progress arc.
        for next_value in ["2", "1", "0"]:
            self.wait(0.72)

            new_num = math(
                next_value,
                52,
                WHITE,
            ).move_to(
                timer_center
            )

            self.play(
                ReplacementTransform(
                    timer_num,
                    new_num,
                ),
                run_time=0.28,
            )
            timer_num = new_num

        self.wait(0.10)

        self.play(
            FadeOut(timer_num),
            FadeOut(timer_track),
            run_time=0.22,
        )

        # ==========================================================
        # Solution.
        # Keep the whole question visible and shift it left.
        # ==========================================================
        problem_group = VGroup(
            question_ar,
            targets,
            name,
            m,
        )

        self.play(
            problem_group.animate.shift(
                LEFT * 2.05
            ),
            run_time=0.68,
            rate_func=smooth,
        )

        solution_title = ar(
            "الحل",
            34,
            ACCENT,
            WEIGHT_BOLD,
        )
        solution_title.move_to([
            3.35,
            1.52,
            0,
        ])

        solution_rule = Line(
            [2.55, 1.22, 0],
            [4.15, 1.22, 0],
            color=ACCENT,
            stroke_width=1.6,
        ).set_opacity(
            0.52
        )

        # Matrix type is the only yellow mathematical item here.
        order = math(
            r"3\times3",
            MATH_SIZE,
            COEFFICIENT,
        ).move_to([
            3.35,
            0.78,
            0,
        ])

        self.play(
            FadeIn(solution_title),
            Create(solution_rule),
            FadeIn(order),
            run_time=0.48,
        )

        answer_ys = [
            0.02,
            -0.77,
            -1.56,
        ]

        guides = None

        for k, (i, j) in enumerate([
            (0, 1),
            (2, 0),
            (1, 2),
        ]):
            guides = self.slide_locate(
                m,
                i,
                j,
                guides=guides,
                pulse=True,
            )

            # Unified size and one MathTex object keep the copied value
            # exactly aligned with b_ij and '='.
            answer = MathTex(
                rf"b_{{{i+1}{j+1}}}",
                "=",
                m.values[i][j],
                font_size=MATH_SIZE,
                color=WHITE,
            )
            answer.arrange(
                RIGHT,
                buff=0.13,
            )
            answer.move_to([
                3.35,
                answer_ys[k],
                0,
            ])

            self.play(
                FadeIn(answer[0]),
                FadeIn(answer[1]),
                TransformFromCopy(
                    m.cell(i, j),
                    answer[2],
                ),
                run_time=0.44,
            )
            self.add(
                answer[2]
            )

        if guides is not None:
            self.play(
                FadeOut(guides),
                run_time=0.25,
            )

        # ==========================================================
        # Keep the approved final-result box, but:
        # - 3x3 is yellow;
        # - b12, b31, b23 and their values remain white.
        # ==========================================================
        final_equation = MathTex(
            r"B:",
            r"3\times3",
            r",\qquad b_{12}=4,\quad b_{31}=5,\quad b_{23}=7",
            font_size=35,
            color=WHITE,
        )
        final_equation[1].set_color(
            COEFFICIENT
        )
        final_equation.move_to([
            0,
            -2.90,
            0,
        ])

        final_box = SurroundingRectangle(
            final_equation,
            color=ACCENT,
            stroke_width=1.5,
            buff=0.20,
        )

        self.show(
            VGroup(
                final_equation,
                final_box,
            )
        )

        self.stop(
            "A2_solution"
        )



    def vectors(self):
        self.clean(keep=(self.heading,))
        self.definition("متجه الصف ومتجه العمود")

        # ==========================================================
        # APPROVED ROW/COLUMN VECTOR DEFINITION SCENE
        # RIGHT: definitions only
        # LEFT: compact form = expanded row/column form
        # ==========================================================
        row_text = ar(
            "أي مصفوفة تتكون من صف واحد تسمى متجه صف.",
            26,
            WHITE,
            WEIGHT_REGULAR,
        )
        row_text.to_edge(RIGHT, buff=0.68)
        row_text.next_to(
            self.heading,
            DOWN,
            buff=0.38,
            aligned_edge=RIGHT,
        )

        x_compact = math(
            r"X=[x_{1j}]_{1\times n}=",
            35,
            WHITE,
        )

        x_general = EntryMatrix(
            [[r"x_{11}", r"x_{12}", r"\cdots", r"x_{1n}"]],
            size=35,
            h_buff=0.38,
            v_buff=0.34,
        )

        x_group = VGroup(
            x_compact,
            x_general,
        ).arrange(
            RIGHT,
            buff=0.15,
        )
        x_group.move_to([
            -3.15,
            0.72,
            0,
        ])

        self.show(row_text)
        self.teaching_pause("V01_row_text")
        self.play(
            FadeIn(x_compact),
            FadeIn(x_general.entries),
            Create(x_general.brackets),
            run_time=0.58,
        )

        row_box = uniform_row_box(
            x_general,
            0,
            ACCENT,
        )

        self.play(
            Create(row_box),
            run_time=0.36,
        )

        self.play(
            LaggedStart(
                *[
                    Indicate(
                        x_general.cell(0, j),
                        color=ACCENT,
                        scale_factor=1.08,
                    )
                    for j in range(x_general.ncols)
                ],
                lag_ratio=0.10,
            ),
            run_time=0.72,
        )

        self.stop(
            "V01_row_definition"
        )

        # ----------------------------------------------------------
        # Column vector — same page
        # ----------------------------------------------------------
        col_text = ar(
            "أي مصفوفة تتكون من عمود واحد تسمى متجه عمود.",
            26,
            WHITE,
            WEIGHT_REGULAR,
        )
        col_text.next_to(
            row_text,
            DOWN,
            buff=1.15,
            aligned_edge=RIGHT,
        )

        y_compact = math(
            r"Y=[y_{i1}]_{m\times1}=",
            35,
            WHITE,
        )

        y_general = EntryMatrix(
            [
                [r"y_{11}"],
                [r"y_{21}"],
                [r"\vdots"],
                [r"y_{m1}"],
            ],
            size=35,
            h_buff=0.38,
            v_buff=0.26,
        )

        y_group = VGroup(
            y_compact,
            y_general,
        ).arrange(
            RIGHT,
            buff=0.15,
        )
        y_group.move_to([
            -3.15,
            -1.12,
            0,
        ])

        self.show(col_text)
        self.teaching_pause("V01_column_text")
        self.play(
            FadeIn(y_compact),
            FadeIn(y_general.entries),
            Create(y_general.brackets),
            run_time=0.58,
        )

        col_box = uniform_col_box(
            y_general,
            0,
            WARM,
        )

        self.play(
            Create(col_box),
            run_time=0.36,
        )

        self.play(
            LaggedStart(
                *[
                    Indicate(
                        y_general.cell(i, 0),
                        color=WARM,
                        scale_factor=1.08,
                    )
                    for i in range(y_general.nrows)
                ],
                lag_ratio=0.10,
            ),
            run_time=0.76,
        )

        self.stop(
            "V01_column_definition"
        )

        # Clear definition content while preserving the heading so it
        # morphs naturally into Example 4.
        self.play(
            FadeOut(row_text),
            FadeOut(x_compact),
            FadeOut(x_general),
            FadeOut(row_box),
            FadeOut(col_text),
            FadeOut(y_compact),
            FadeOut(y_general),
            FadeOut(col_box),
            run_time=0.40,
        )

        # ==========================================================
        # Example 4 — unchanged
        # ==========================================================
        self.example(
            4,
            "متجه الصف ومتجه العمود"
        )

        reference_ar = at(
            ar(
                "صف واحد — متجه صف     |     عمود واحد — متجه عمود",
                25,
                MUTED,
            ),
            0,
            1.68,
        )
        self.show(
            reference_ar
        )

        x = matrix(
            [[2, -1, 3]],
            x=-2.5,
            y=-0.25,
        )
        xlabel = math(
            "X="
        ).next_to(
            x,
            LEFT,
        )
        self.show(
            x,
            xlabel,
        )
        self.stop(
            "V02_row"
        )

        y = matrix(
            [[2], [-1], [3]],
            x=3.0,
            y=-0.25,
            v_buff=0.35,
        )

        self.play(
            *[
                TransformFromCopy(
                    x.cell(0, j),
                    y.cell(j, 0),
                )
                for j in range(3)
            ],
            Create(y.brackets),
            run_time=1,
        )
        self.add(y)

        ylabel = math(
            "Y="
        ).next_to(
            y,
            LEFT,
        )
        self.show(
            ylabel
        )

        self.show(
            at(
                math(
                    r"1\times3",
                    40,
                    ACCENT,
                ),
                -2.5,
                -1.65,
            ),
            at(
                math(
                    r"3\times1",
                    40,
                    WARM,
                ),
                3,
                -2.1,
            ),
            at(
                ar(
                    "نفس العناصر ولكن بأبعاد مختلفة",
                    28,
                    WHITE,
                ),
                0,
                -3.05,
            ),
        )
        self.stop(
            "V02_comparison"
        )

    def square_matrix(self):
        self.clean(keep=(self.heading,))
        self.definition("المصفوفة المربعة")

        square_definition = self.definition_note(
            "المصفوفة المربعة هي أي مصفوفة يكون فيها عدد الصفوف مساويًا لعدد الأعمدة، أي من النوع n × n (من الدرجة n).",
            size=27,
            max_width=5.30,
            max_height=2.00,
            buff=0.38,
        )

        compact = MathTex(r"A=[a_{ij}]_{n\times n}", font_size=41, color=WHITE)
        compact.move_to([-3.45, 1.32, 0])
        self.show(square_definition)
        self.teaching_pause("S01_definition_text")
        self.play(Write(compact), run_time=0.62)
        self.teaching_pause("S01_definition_formula")
        self.play(Indicate(compact, color=ACCENT, scale_factor=1.06), run_time=0.48)

        generic = matrix(
            [
                [r"a_{11}", r"a_{12}", r"\cdots", r"a_{1n}"],
                [r"a_{21}", r"a_{22}", r"\cdots", r"a_{2n}"],
                [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
                [r"a_{n1}", r"a_{n2}", r"\cdots", r"a_{nn}"],
            ],
            x=-3.45,
            y=-0.50,
            size=31,
            h_buff=0.38,
            v_buff=0.26,
        )
        self.play(TransformFromCopy(compact, generic), run_time=0.82)
        self.add(generic)

        degree = VGroup(math("n", 31, ACCENT), ar("من الدرجة", 24, MUTED, WEIGHT_REGULAR)).arrange(RIGHT, buff=0.12)
        degree.next_to(generic, DOWN, buff=0.30)
        self.play(FadeIn(degree), run_time=0.34)
        self.stop("S01_square_degree")
        self.play(FadeOut(degree), run_time=0.24)

        main_label = ar("القطر الرئيسي", 27, ACCENT, WEIGHT_BOLD)
        main_label.next_to(generic, DOWN, buff=0.28)
        main_note = math(r"a_{11},\ a_{22},\ \ldots,\ a_{nn}\qquad i=j", 30, WHITE)
        main_note.next_to(main_label, DOWN, buff=0.20)
        main_coords = [(0, 0), (1, 1), (2, 2), (3, 3)]
        self.play(generic.entries.animate.set_opacity(0.18), FadeIn(main_label), FadeIn(main_note), run_time=0.42)
        for i, j in main_coords:
            self.play(generic.cell(i, j).animate.set_opacity(1).set_color(ACCENT), run_time=0.18)
            self.play(Indicate(generic.cell(i, j), color=ACCENT, scale_factor=1.12), run_time=0.32)
        self.play(Indicate(main_note, color=ACCENT, scale_factor=1.04), run_time=0.46)
        self.stop("S01_main_diagonal")

        secondary_label = ar("القطر الفرعي", 27, WARM, WEIGHT_BOLD)
        secondary_label.next_to(generic, DOWN, buff=0.28)
        self.play(
            *[generic.cell(i, j).animate.set_color(WHITE) for i, j in main_coords],
            FadeOut(main_note),
            ReplacementTransform(main_label, secondary_label),
            run_time=0.30,
        )
        secondary_coords = [(0, 3), (1, 2), (2, 1), (3, 0)]
        for i, j in secondary_coords:
            self.play(generic.cell(i, j).animate.set_opacity(1).set_color(WARM), run_time=0.16)
            self.play(Indicate(generic.cell(i, j), color=WARM, scale_factor=1.10), run_time=0.28)
        self.stop("S01_secondary_diagonal")

        self.play(FadeOut(square_definition), FadeOut(compact), FadeOut(generic), FadeOut(secondary_label), run_time=0.42)

        self.example(5, "أقطار المصفوفة المربعة")
        m = matrix([[1, 4, -2], [3, 0, 7], [5, 8, 6]], y=-0.25, v_buff=0.35)
        m_name = math("A=").next_to(m, LEFT)
        ref = VGroup(ar("عناصر القطر الرئيسي", 25, MUTED, WEIGHT_REGULAR), math(r"i=j", 31, ACCENT)).arrange(RIGHT, buff=0.24)
        ref.next_to(m, UP, buff=0.36)
        self.show(m, m_name, ref)

        answer_positions = [[-3.20, -2.55, 0], [0.00, -2.55, 0], [3.20, -2.55, 0]]
        for i in range(3):
            self.play(m.cell(i, i).animate.set_color(ACCENT), run_time=0.22)
            lhs = math(rf"a_{{{i+1}{i+1}}}", 38, WHITE)
            eqs = math("=", 38, WHITE)
            val = math(str(m.values[i][i]), 38, WHITE)
            answer_eq = VGroup(lhs, eqs, val).arrange(RIGHT, buff=0.11)
            answer_eq.move_to(answer_positions[i])
            val.set_y(lhs.get_y() + 0.03)
            card = RoundedRectangle(width=max(2.25, answer_eq.width + 0.42), height=0.78, corner_radius=0.10, stroke_width=1.25, color=ACCENT)
            card.set_stroke(opacity=0.42)
            card.set_fill(WHITE, opacity=0.015)
            card.move_to(answer_eq)
            self.play(FadeIn(card), FadeIn(lhs), FadeIn(eqs), TransformFromCopy(m.cell(i, i), val), run_time=0.45)
            self.add(val)
        self.stop("S02_example5")

    def submatrices(self):
        self.clean()
        self.definition("المصفوفات الجزئية")

        # ==========================================================
        # Definition — right side, following the lecture sheet.
        # ==========================================================
        sub_definition = self.definition_note(
            "أي مصفوفة ناتجة عن حذف بعض الصفوف أو بعض الأعمدة أو كليهما "
            "من مصفوفة تسمى مصفوفة جزئية من المصفوفة الأصلية.",
            size=26,
            max_width=5.30,
            max_height=2.15,
            buff=0.38,
        )

        # ==========================================================
        # Left side — new conceptual animation.
        # A symbolic 3x3 matrix remains in place while one row and
        # one column are removed to produce a submatrix below it.
        # ==========================================================
        symbolic = matrix(
            [
                [
                    r"a_{11}",
                    r"a_{12}",
                    r"a_{13}",
                ],
                [
                    r"a_{21}",
                    r"a_{22}",
                    r"a_{23}",
                ],
                [
                    r"a_{31}",
                    r"a_{32}",
                    r"a_{33}",
                ],
            ],
            x=-3.35,
            y=0.52,
            size=35,
            h_buff=0.42,
            v_buff=0.33,
        )

        symbolic_name = math(
            "A=",
            36,
            WHITE,
        ).next_to(
            symbolic,
            LEFT,
            buff=0.24,
        )

        self.show(sub_definition)
        self.teaching_pause("SM01_definition_text")
        self.play(
            FadeIn(symbolic_name),
            FadeIn(symbolic.entries),
            Create(symbolic.brackets),
            run_time=0.62,
        )
        self.add(symbolic)

        self.stop(
            "SM01_source"
        )

        row_delete = uniform_row_box(
            symbolic,
            1,
            DELETE,
        )
        col_delete = uniform_col_box(
            symbolic,
            1,
            DELETE,
        )

        self.play(
            Create(row_delete),
            Create(col_delete),
            run_time=0.42,
        )

        removed = VGroup(
            *[
                symbolic.cell(i, j)
                for i in range(3)
                for j in range(3)
                if i == 1 or j == 1
            ]
        )

        self.play(
            removed.animate.set_color(
                DELETE
            ),
            run_time=0.32,
        )

        sub = matrix(
            [
                [
                    r"a_{11}",
                    r"a_{13}",
                ],
                [
                    r"a_{31}",
                    r"a_{33}",
                ],
            ],
            x=-3.35,
            y=-1.78,
            size=35,
            h_buff=0.46,
            v_buff=0.34,
        )

        sub_name = math(
            r"A'=",
            36,
            WHITE,
        ).next_to(
            sub,
            LEFT,
            buff=0.24,
        )

        arrow = Arrow(
            symbolic.get_bottom() + DOWN * 0.12,
            sub.get_top() + UP * 0.12,
            buff=0.08,
            stroke_width=2.0,
            color=MUTED,
            max_tip_length_to_length_ratio=0.16,
        )

        survivor_coords = [
            (0, 0),
            (0, 2),
            (2, 0),
            (2, 2),
        ]
        target_coords = [
            (0, 0),
            (0, 1),
            (1, 0),
            (1, 1),
        ]

        self.play(
            GrowArrow(arrow),
            FadeIn(sub_name),
            *[
                TransformFromCopy(
                    symbolic.cell(si, sj),
                    sub.cell(ti, tj),
                )
                for (si, sj), (ti, tj) in zip(
                    survivor_coords,
                    target_coords,
                )
            ],
            Create(sub.brackets),
            run_time=0.92,
        )
        self.add(sub)

        self.stop(
            "SM01_concept"
        )

        self.play(
            FadeOut(sub_definition),
            FadeOut(symbolic_name),
            FadeOut(symbolic),
            FadeOut(row_delete),
            FadeOut(col_delete),
            FadeOut(sub),
            FadeOut(sub_name),
            FadeOut(arrow),
            run_time=0.42,
        )

        # ==========================================================
        # Example 6 — title and source A stay fixed for all cases.
        # ==========================================================
        self.example(
            6,
            "استخراج المصفوفات الجزئية"
        )

        general_cue = ar(
            "حذف صفوف أو أعمدة أو كليهما",
            24,
            MUTED,
            WEIGHT_REGULAR,
        )
        general_cue.move_to([
            0,
            1.62,
            0,
        ])

        instruction = ar(
            "حذف الصف الثالث والعمود الثالث",
            27,
            WHITE,
            WEIGHT_BOLD,
        )
        instruction.move_to([
            0,
            1.06,
            0,
        ])

        original = [
            [5, 1, 3],
            [-1, 0, 8],
            [2, 3, 4],
        ]

        source = matrix(
            original,
            x=-3.10,
            y=-0.72,
            size=42,
            h_buff=0.50,
            v_buff=0.35,
        )
        source_name = math(
            "A=",
            40,
            WHITE,
        ).next_to(
            source,
            LEFT,
            buff=0.26,
        )

        arrow = Arrow(
            [-0.55, -0.72, 0],
            [0.95, -0.72, 0],
            buff=0.08,
            color=MUTED,
            stroke_width=2.0,
            max_tip_length_to_length_ratio=0.16,
        )

        self.show(
            general_cue,
            instruction,
            source,
            source_name,
        )
        self.play(
            GrowArrow(arrow),
            run_time=0.36,
        )

        cases = [
            (
                [2],
                [2],
                "حذف الصف الثالث والعمود الثالث",
                "SM03",
            ),
            (
                [0],
                [1],
                "حذف الصف الأول والعمود الثاني",
                "SM04",
            ),
            (
                [0],
                [],
                "حذف الصف الأول",
                "SM05",
            ),
        ]

        current_result = None
        current_result_name = None
        current_selection = None

        for case_index, (
            deleted_rows,
            deleted_cols,
            instruction_text,
            stage,
        ) in enumerate(cases):

            if case_index > 0:
                new_instruction = ar(
                    instruction_text,
                    27,
                    WHITE,
                    WEIGHT_BOLD,
                )
                new_instruction.move_to(
                    instruction
                )
                self.play(
                    ReplacementTransform(
                        instruction,
                        new_instruction,
                    ),
                    run_time=0.34,
                )
                instruction = new_instruction

            selection_parts = []

            for r in deleted_rows:
                selection_parts.append(
                    uniform_row_box(
                        source,
                        r,
                        DELETE,
                    )
                )

            for c in deleted_cols:
                selection_parts.append(
                    uniform_col_box(
                        source,
                        c,
                        DELETE,
                    )
                )

            selection = VGroup(
                *selection_parts
            )

            removed_coords = [
                (i, j)
                for i in range(3)
                for j in range(3)
                if (
                    i in deleted_rows
                    or j in deleted_cols
                )
            ]

            removed_cells = VGroup(
                *[
                    source.cell(i, j)
                    for i, j in removed_coords
                ]
            )

            self.play(
                LaggedStart(
                    *[
                        Create(box)
                        for box in selection
                    ],
                    lag_ratio=0.08,
                ),
                removed_cells.animate.set_color(
                    DELETE
                ),
                run_time=0.48,
            )

            self.teaching_pause(stage + "_selection")
            keep_rows = [
                i
                for i in range(3)
                if i not in deleted_rows
            ]
            keep_cols = [
                j
                for j in range(3)
                if j not in deleted_cols
            ]

            result_matrix = matrix(
                [
                    [
                        original[i][j]
                        for j in keep_cols
                    ]
                    for i in keep_rows
                ],
                x=3.95,
                y=-0.72,
                size=42,
                h_buff=0.50,
                v_buff=0.35,
            )

            result_name = math(
                r"A'=",
                40,
                WHITE,
            ).next_to(
                result_matrix,
                LEFT,
                buff=0.26,
            )

            target_pairs = [
                (
                    (si, sj),
                    (ti, tj),
                )
                for ti, si in enumerate(keep_rows)
                for tj, sj in enumerate(keep_cols)
            ]

            self.play(
                FadeIn(result_name),
                *[
                    TransformFromCopy(
                        source.cell(si, sj),
                        result_matrix.cell(ti, tj),
                    )
                    for (
                        (si, sj),
                        (ti, tj),
                    ) in target_pairs
                ],
                Create(result_matrix.brackets),
                run_time=0.82,
            )
            self.add(
                result_matrix
            )

            self.stop(
                stage + "_result"
            )

            # Reset only the case-specific objects.  A, the title,
            # the general cue and the arrow remain on screen.
            self.play(
                FadeOut(result_matrix),
                FadeOut(result_name),
                FadeOut(selection),
                removed_cells.animate.set_color(
                    WHITE
                ),
                run_time=0.34,
            )

        self.stop(
            "SM06_complete"
        )


    def equality(self):
        self.clean(keep=(self.heading,))
        self.definition("تساوي المصفوفات")

        eq_intro = ar(
            "تعرف المصفوفتان بأنهما متساويتان إذا وفقط إذا تحقق شرطان أساسيان:",
            25,
            WHITE,
            WEIGHT_REGULAR,
        )
        eq_intro.to_edge(RIGHT, buff=0.68)
        eq_intro.next_to(self.heading, DOWN, buff=0.36, aligned_edge=RIGHT)
        condition1 = ar("الشرط الأول: المصفوفتان لهما نفس النوع.", 24, WHITE, WEIGHT_BOLD)
        condition1.next_to(eq_intro, DOWN, buff=0.30, aligned_edge=RIGHT)
        condition2 = ar("الشرط الثاني: المداخل المتناظرة للمصفوفتين متساوية.", 24, WHITE, WEIGHT_BOLD)
        condition2.next_to(condition1, DOWN, buff=0.28, aligned_edge=RIGHT)

        A = matrix([[r"a_{11}", r"a_{12}"], [r"a_{21}", r"a_{22}"]], x=-4.65, y=-0.12, size=31, h_buff=0.38, v_buff=0.32)
        B = matrix([[r"b_{11}", r"b_{12}"], [r"b_{21}", r"b_{22}"]], x=-1.82, y=-0.12, size=31, h_buff=0.38, v_buff=0.32)
        A_label = math("A", 34, WHITE).next_to(A, UP, buff=0.18)
        B_label = math("B", 34, WHITE).next_to(B, UP, buff=0.18)
        equals = math("=", 42, WHITE).move_to([-3.23, -0.12, 0])

        self.show(eq_intro)
        self.teaching_pause("EQ01_definition_text")
        self.play(FadeIn(A), FadeIn(B), FadeIn(A_label), FadeIn(B_label), FadeIn(equals), run_time=0.60)
        A_order = math(r"2\times2", 31, ACCENT).next_to(A, DOWN, buff=0.24)
        B_order = math(r"2\times2", 31, ACCENT).next_to(B, DOWN, buff=0.24)
        self.play(FadeIn(condition1), FadeIn(A_order), FadeIn(B_order), run_time=0.38)
        self.play(Indicate(A_order, color=ACCENT, scale_factor=1.10), Indicate(B_order, color=ACCENT, scale_factor=1.10), run_time=0.48)
        self.stop("EQ01_same_order")

        self.play(FadeIn(condition2), run_time=0.40)
        equation_positions = [[-3.23, -1.42, 0], [-3.23, -1.92, 0], [-3.23, -2.42, 0], [-3.23, -2.92, 0]]
        correspondence_equations = VGroup()
        for k, (i, j) in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
            left_box = SurroundingRectangle(A.cell(i, j), color=ACCENT, stroke_width=1.8, buff=0.055)
            right_box = SurroundingRectangle(B.cell(i, j), color=WARM, stroke_width=1.8, buff=0.055)
            self.play(Create(left_box), Create(right_box), run_time=0.28)
            pair_equation = MathTex(rf"a_{{{i+1}{j+1}}}", "=", rf"b_{{{i+1}{j+1}}}", font_size=29, color=WHITE)
            pair_equation.arrange(RIGHT, buff=0.10)
            pair_equation.move_to(equation_positions[k])
            self.play(TransformFromCopy(A.cell(i, j), pair_equation[0]), FadeIn(pair_equation[1]), TransformFromCopy(B.cell(i, j), pair_equation[2]), run_time=0.46)
            self.add(pair_equation)
            correspondence_equations.add(pair_equation)
            self.play(FadeOut(left_box), FadeOut(right_box), run_time=0.18)

        final_ab = math(r"A=B", 39, ACCENT).move_to([-3.23, -3.35, 0])
        self.play(FadeIn(final_ab), run_time=0.34)
        self.play(Indicate(final_ab, color=ACCENT, scale_factor=1.10), run_time=0.48)
        self.stop("EQ01_definition_complete")

        self.play(FadeOut(eq_intro), FadeOut(condition1), FadeOut(condition2), FadeOut(A), FadeOut(B), FadeOut(A_label), FadeOut(B_label), FadeOut(equals), FadeOut(A_order), FadeOut(B_order), FadeOut(correspondence_equations), FadeOut(final_ab), run_time=0.42)

        self.example(7, "تساوي مصفوفتين")
        a = matrix([["x+1", "2y"], [3, "z-1"]], x=-2.00, y=-0.05, size=44)
        b = matrix([[4, -6], [3, 1]], x=2.00, y=-0.05, size=44)
        equals_x = (a.get_right()[0] + b.get_left()[0]) / 2
        equals_sign = math("=", 48, WHITE).move_to([equals_x, -0.05, 0])
        reference_ar = ar("نفس النوع، والمداخل المتناظرة متساوية", 25, MUTED, WEIGHT_REGULAR)
        reference_ar.next_to(VGroup(a, b, equals_sign), UP, buff=0.24)
        self.show(reference_ar, a, b, equals_sign)
        self.stop("EQ02_question")

        cases = [(0,0,"x+1=4","x=3",-3.00),(0,1,"2y=-6","y=-3",0.00),(1,0,"3=3",None,None),(1,1,"z-1=1","z=2",3.00)]
        for k, (i, j, equation_tex, answer_tex, card_x) in enumerate(cases):
            guides = VGroup(SurroundingRectangle(a.cell(i, j), color=ACCENT, stroke_width=2.0, buff=0.06), SurroundingRectangle(b.cell(i, j), color=WARM, stroke_width=2.0, buff=0.06))
            self.play(Create(guides[0]), Create(guides[1]), run_time=0.28)
            scalar = math(equation_tex, 38, WHITE).move_to([0, -1.58, 0])
            self.play(TransformFromCopy(VGroup(a.cell(i, j), b.cell(i, j)), scalar), run_time=0.44)
            if answer_tex is not None:
                answer = math(answer_tex, 38, WHITE).move_to([card_x, -2.68, 0])
                card = RoundedRectangle(width=max(2.20, answer.width + 0.48), height=0.80, corner_radius=0.10, stroke_width=1.25, color=ACCENT)
                card.set_stroke(opacity=0.44)
                card.set_fill(WHITE, opacity=0.015)
                card.move_to(answer)
                self.play(FadeIn(card), TransformFromCopy(scalar, answer), run_time=0.44)
                self.add(answer)
            else:
                verified = ar("محققة", 22, MUTED, WEIGHT_BOLD).next_to(scalar, RIGHT, buff=0.22)
                self.play(FadeIn(verified), run_time=0.24)
                self.wait(0.12)
                self.play(FadeOut(verified), run_time=0.18)
            self.stop(f"EQ0{k+3}_entry")
            self.play(FadeOut(guides), FadeOut(scalar), run_time=0.24)
        self.stop("EQ06_result")


    def exercises(self):
        self.clean(keep=(self.header,))

        if self.header is not None and self.header in self.mobjects:
            self.play(
                self.header.animate.shift(UP * 0.42).set_opacity(0),
                run_time=0.35,
            )

        # --------------------------------------------------------
        # Section title
        # --------------------------------------------------------
        intro_title = ar(
            "تمارين متنوعة",
            46,
            WHITE,
            WEIGHT_BOLD,
        ).move_to([0, 0.2, 0])

        self.play(
            FadeIn(intro_title),
            run_time=0.35,
        )

        heading_target = ar(
            "تمارين متنوعة",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        heading_target.to_edge(
            RIGHT,
            buff=0.60,
        ).set_y(3.12)

        self.play(
            Transform(
                intro_title,
                heading_target,
            ),
            run_time=0.55,
        )
        self.heading = intro_title

        self.stop(
            "EX00_section"
        )

        # ========================================================
        # Exercise 1
        # ========================================================
        ex1_heading = ar(
            "تمرين 1",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex1_heading.to_edge(
            RIGHT,
            buff=0.60,
        ).set_y(3.12)

        self.play(
            ReplacementTransform(
                self.heading,
                ex1_heading,
            ),
            run_time=0.35,
        )
        self.heading = ex1_heading

        prompt1 = ar(
            "أوجد المصفوفات التي تحقق الشروط الآتية",
            23,
            WHITE,
            WEIGHT_REGULAR,
        )
        prompt1.to_edge(
            RIGHT,
            buff=0.60,
        ).set_y(2.63)

        self.show(
            prompt1
        )

        # --------------------------------------------------------
        # First show ALL parts together.
        # A, C and D are separated clearly on the left.
        # "ثم أوجد" sits on the right.
        # --------------------------------------------------------
        overview_A = math(
            r"A=[a_{ij}]_{3\times3},\quad a_{ij}=2i-j",
            27,
            WHITE,
        )
        overview_A.to_edge(
            LEFT,
            buff=0.58,
        ).set_y(1.95)

        overview_C = math(
            r"C=[c_{ij}]_{3\times2},\quad c_{ij}=i^{1-j}",
            27,
            WHITE,
        )
        overview_C.to_edge(
            LEFT,
            buff=0.58,
        ).set_y(1.15)

        overview_D = math(
            r"D=[d_{ij}]_{2\times4},\quad "
            r"d_{ij}=\begin{cases}"
            r"i+j&i>j\\"
            r"0&i=j\\"
            r"i-j&i<j"
            r"\end{cases}",
            25,
            WHITE,
        )
        overview_D.to_edge(
            LEFT,
            buff=0.58,
        ).set_y(0.10)

        overview_then = ar(
            "ثم أوجد",
            23,
            WHITE,
            WEIGHT_BOLD,
        )
        overview_then.to_edge(
            RIGHT,
            buff=0.70,
        ).set_y(0.50)

        overview_final = math(
            r"a_{31}+d_{22}-c_{11}",
            30,
            WHITE,
        )
        overview_final.next_to(
            overview_then,
            DOWN,
            buff=0.16,
            aligned_edge=RIGHT,
        )

        overview = VGroup(
            overview_A,
            overview_C,
            overview_D,
            overview_then,
            overview_final,
        )

        for part_number, part in enumerate((overview_A, overview_C, overview_D, VGroup(overview_then, overview_final)), 1):
            self.show(part, time=0.50)
            self.teaching_pause(f"EX01_overview_part_{part_number}", "board solution")

        self.stop(
            "EX01_all_parts"
        )

        # Hide the overview before solving each part separately.
        self.play(
            FadeOut(overview),
            run_time=0.35,
        )

        # --------------------------------------------------------
        # Individual part A — placed high, leaving the board empty.
        # --------------------------------------------------------
        active_A = math(
            r"A=[a_{ij}]_{3\times3},\quad a_{ij}=2i-j",
            30,
            WHITE,
        )
        active_A.to_edge(
            LEFT,
            buff=0.65,
        ).set_y(2.02)

        self.play(
            FadeIn(active_A),
            run_time=0.32,
        )
        self.stop(
            "EX01_A",
            "board solution",
        )
        self.play(
            FadeOut(active_A),
            run_time=0.28,
        )

        # --------------------------------------------------------
        # Individual part C
        # --------------------------------------------------------
        active_C = math(
            r"C=[c_{ij}]_{3\times2},\quad c_{ij}=i^{1-j}",
            30,
            WHITE,
        )
        active_C.to_edge(
            LEFT,
            buff=0.65,
        ).set_y(2.02)

        self.play(
            FadeIn(active_C),
            run_time=0.32,
        )
        self.stop(
            "EX01_C",
            "board solution",
        )
        self.play(
            FadeOut(active_C),
            run_time=0.28,
        )

        # --------------------------------------------------------
        # Individual part D
        # --------------------------------------------------------
        active_D = math(
            r"D=[d_{ij}]_{2\times4},\quad "
            r"d_{ij}=\begin{cases}"
            r"i+j&i>j\\"
            r"0&i=j\\"
            r"i-j&i<j"
            r"\end{cases}",
            28,
            WHITE,
        )
        active_D.to_edge(
            LEFT,
            buff=0.65,
        ).set_y(1.85)

        self.play(
            FadeIn(active_D),
            run_time=0.32,
        )
        self.stop(
            "EX01_D",
            "board solution",
        )
        self.play(
            FadeOut(active_D),
            run_time=0.28,
        )

        # --------------------------------------------------------
        # Final requested expression only + question mark.
        # --------------------------------------------------------
        final_request_label = ar(
            "ثم أوجد",
            23,
            WHITE,
            WEIGHT_BOLD,
        )
        final_request_label.to_edge(
            RIGHT,
            buff=0.70,
        ).set_y(2.05)

        final_request = math(
            r"a_{31}+d_{22}-c_{11}=?",
            32,
            WHITE,
        )
        final_request.to_edge(
            LEFT,
            buff=0.65,
        ).set_y(2.00)

        self.play(
            FadeIn(final_request_label),
            FadeIn(final_request),
            run_time=0.34,
        )
        self.stop(
            "EX01_final_request",
            "board solution",
        )

        self.play(
            FadeOut(final_request_label),
            FadeOut(final_request),
            FadeOut(prompt1),
            run_time=0.30,
        )

        # ========================================================
        # Exercise 2
        # ========================================================
        ex2_heading = ar(
            "تمرين 2",
            32,
            ACCENT,
            WEIGHT_BOLD,
        )
        ex2_heading.to_edge(
            RIGHT,
            buff=0.60,
        ).set_y(3.12)

        self.play(
            ReplacementTransform(
                self.heading,
                ex2_heading,
            ),
            run_time=0.35,
        )
        self.heading = ex2_heading

        prompt2 = ar(
            "أوجد قيم المتغيرات",
            23,
            WHITE,
            WEIGHT_REGULAR,
        )
        prompt2.to_edge(
            RIGHT,
            buff=0.60,
        ).set_y(2.62)

        variables2 = math(
            r"x,\ y,\ z,\ w",
            29,
            WHITE,
        )
        variables2.next_to(
            prompt2,
            LEFT,
            buff=0.18,
        )

        relation = math(
            r"\begin{bmatrix}"
            r"x+y&2z+w\\"
            r"-y+x&w-z"
            r"\end{bmatrix}"
            r"="
            r"\begin{bmatrix}"
            r"2&1\\"
            r"3&4"
            r"\end{bmatrix}",
            34,
            WHITE,
        )
        relation.to_edge(
            LEFT,
            buff=0.65,
        ).set_y(1.78)

        self.show(
            prompt2,
            variables2,
            relation,
        )

        self.stop(
            "EX02_question",
            "board solution",
        )


    def theoretical_test(self):
        self.clean(keep=(self.header,))

        if self.header is not None and self.header in self.mobjects:
            self.play(
                self.header.animate.shift(DOWN * 0.42).set_opacity(1),
                run_time=0.35,
            )

        self.theory()

        # ========================================================
        # Question 1
        # ========================================================
        q1 = ar(
            "المصفوفة التالية: هل هي متجه صف أم متجه عمود أم مصفوفة مربعة؟",
            28,
            WHITE,
            WEIGHT_BOLD,
        )
        q1.move_to([
            0,
            1.55,
            0,
        ])

        # Only matrix name + its type as a subscript.
        matrix_name_q1 = math(
            r"A_{1\times1}",
            52,
            WHITE,
        )
        matrix_name_q1.move_to([
            0,
            0.62,
            0,
        ])

        self.show(
            q1,
            matrix_name_q1,
        )

        # Lower countdown.
        timer_center = np.array([
            0,
            -1.15,
            0.0,
        ])

        self.teaching_pause("T01_prompt", "student attempt")
        timer_track = Circle(
            radius=0.58,
            color=ACCENT,
            stroke_width=2.3,
        )
        timer_track.set_stroke(
            opacity=0.72
        )
        timer_track.move_to(
            timer_center
        )

        timer_num = math(
            "3",
            44,
            WHITE,
        ).move_to(
            timer_center
        )

        self.play(
            FadeIn(timer_track),
            FadeIn(timer_num),
            run_time=0.20,
        )

        for next_value in [
            "2",
            "1",
            "0",
        ]:
            self.wait(0.72)

            new_num = math(
                next_value,
                44,
                WHITE,
            ).move_to(
                timer_center
            )

            self.play(
                ReplacementTransform(
                    timer_num,
                    new_num,
                ),
                run_time=0.28,
            )
            timer_num = new_num

        self.play(
            FadeOut(timer_num),
            FadeOut(timer_track),
            run_time=0.22,
        )

        answer1 = ar(
            "متجه صف ومتجه عمود ومصفوفة مربعة معًا.",
            25,
            WHITE,
            WEIGHT_BOLD,
        )

        ans_box1 = RoundedRectangle(
            width=answer1.width + 0.55,
            height=max(
                0.88,
                answer1.height + 0.24,
            ),
            corner_radius=0.10,
            stroke_width=1.25,
            color=ACCENT,
        )
        ans_box1.set_stroke(
            opacity=0.46
        )
        ans_box1.set_fill(
            WHITE,
            opacity=0.015,
        )

        # Answer is directly below the question/content.
        ans_box1.move_to([
            0,
            -0.32,
            0,
        ])
        answer1.move_to(
            ans_box1.get_center()
        )

        self.play(
            FadeIn(ans_box1),
            FadeIn(answer1),
            run_time=0.40,
        )

        self.stop(
            "T01_question",
            "student attempt",
        )

        # ========================================================
        # Question 2
        # ========================================================
        self.clean(
            keep=(
                self.header,
                self.heading,
            )
        )
        self.theory()

        # Build the line visually from LEFT to RIGHT in reverse
        # component order so the sentence reads correctly RTL:
        #
        # ما موقع العنصر  a_32  في مصفوفة من النوع  3×4 ؟
        q2_question_mark = ar(
            "؟",
            28,
            WHITE,
            WEIGHT_BOLD,
        )
        q2_order = math(
            r"3\times4",
            40,
            WHITE,
        )
        q2_middle = ar(
            "في مصفوفة من النوع",
            26,
            WHITE,
            WEIGHT_BOLD,
        )
        q2_entry = math(
            r"a_{32}",
            42,
            WHITE,
        )
        q2_start = ar(
            "ما موقع العنصر",
            28,
            WHITE,
            WEIGHT_BOLD,
        )

        q2 = VGroup(
            q2_question_mark,
            q2_order,
            q2_middle,
            q2_entry,
            q2_start,
        ).arrange(
            RIGHT,
            buff=0.13,
        )
        q2.move_to([
            0,
            1.45,
            0,
        ])

        self.show(
            q2
        )

        self.teaching_pause("T02_prompt", "student attempt")
        timer_track = Circle(
            radius=0.58,
            color=ACCENT,
            stroke_width=2.3,
        )
        timer_track.set_stroke(
            opacity=0.72
        )
        timer_track.move_to(
            timer_center
        )

        timer_num = math(
            "3",
            44,
            WHITE,
        ).move_to(
            timer_center
        )

        self.play(
            FadeIn(timer_track),
            FadeIn(timer_num),
            run_time=0.20,
        )

        for next_value in [
            "2",
            "1",
            "0",
        ]:
            self.wait(0.72)

            new_num = math(
                next_value,
                44,
                WHITE,
            ).move_to(
                timer_center
            )

            self.play(
                ReplacementTransform(
                    timer_num,
                    new_num,
                ),
                run_time=0.28,
            )
            timer_num = new_num

        self.play(
            FadeOut(timer_num),
            FadeOut(timer_track),
            run_time=0.22,
        )

        answer2 = ar(
            "يقع في الصف الثالث والعمود الثاني.",
            25,
            WHITE,
            WEIGHT_BOLD,
        )

        ans_box2 = RoundedRectangle(
            width=answer2.width + 0.55,
            height=max(
                0.88,
                answer2.height + 0.24,
            ),
            corner_radius=0.10,
            stroke_width=1.25,
            color=ACCENT,
        )
        ans_box2.set_stroke(
            opacity=0.46
        )
        ans_box2.set_fill(
            WHITE,
            opacity=0.015,
        )

        ans_box2.move_to([
            0,
            0.15,
            0,
        ])
        answer2.move_to(
            ans_box2.get_center()
        )

        self.play(
            FadeIn(ans_box2),
            FadeIn(answer2),
            run_time=0.40,
        )

        self.stop(
            "T02_question",
            "student attempt",
        )

        # ========================================================
        # Question 3
        # ========================================================
        self.clean(
            keep=(
                self.header,
                self.heading,
            )
        )
        self.theory()

        q3 = at(
            ar(
                "أي العناصر التالية تنتمي إلى القطر الرئيسي؟",
                28,
                WHITE,
                WEIGHT_BOLD,
            ),
            0,
            1.50,
        )

        q3_visual = math(
            r"a_{11},\qquad a_{23},\qquad a_{33}",
            46,
            WHITE,
        ).move_to([
            0,
            0.55,
            0,
        ])

        self.show(
            q3,
            q3_visual,
        )

        self.teaching_pause("T03_prompt", "student attempt")
        timer_track = Circle(
            radius=0.58,
            color=ACCENT,
            stroke_width=2.3,
        )
        timer_track.set_stroke(
            opacity=0.72
        )
        timer_track.move_to(
            timer_center
        )

        timer_num = math(
            "3",
            44,
            WHITE,
        ).move_to(
            timer_center
        )

        self.play(
            FadeIn(timer_track),
            FadeIn(timer_num),
            run_time=0.20,
        )

        for next_value in [
            "2",
            "1",
            "0",
        ]:
            self.wait(0.72)

            new_num = math(
                next_value,
                44,
                WHITE,
            ).move_to(
                timer_center
            )

            self.play(
                ReplacementTransform(
                    timer_num,
                    new_num,
                ),
                run_time=0.28,
            )
            timer_num = new_num

        self.play(
            FadeOut(timer_num),
            FadeOut(timer_track),
            run_time=0.22,
        )

        answer3_top = ar(
            "العنصران المنتميان إلى القطر الرئيسي هما",
            24,
            WHITE,
            WEIGHT_BOLD,
        )

        answer3_math = VGroup(
            math(
                r"a_{11}",
                34,
                WHITE,
            ),
            ar(
                "و",
                24,
                WHITE,
                WEIGHT_BOLD,
            ),
            math(
                r"a_{33}",
                34,
                WHITE,
            ),
        ).arrange(
            RIGHT,
            buff=0.16,
        )

        answer3 = VGroup(
            answer3_top,
            answer3_math,
        ).arrange(
            DOWN,
            buff=0.12,
        )

        ans_box3 = RoundedRectangle(
            width=max(
                answer3_top.width,
                answer3_math.width,
            ) + 0.65,
            height=answer3.height + 0.36,
            corner_radius=0.10,
            stroke_width=1.25,
            color=ACCENT,
        )
        ans_box3.set_stroke(
            opacity=0.46
        )
        ans_box3.set_fill(
            WHITE,
            opacity=0.015,
        )

        ans_box3.move_to([
            0,
            -0.95,
            0,
        ])
        answer3.move_to(
            ans_box3.get_center()
        )

        self.play(
            FadeIn(ans_box3),
            FadeIn(answer3),
            run_time=0.40,
        )

        self.stop(
            "T03_question",
            "student attempt",
        )


    def homework_section(self):
        self.clean(
            keep=(
                self.header,
                self.heading,
            )
        )

        self.homework(1)

        prompt1 = ar(
            "أوجد المصفوفات التي تحقق الشروط الآتية",
            28,
            WHITE,
            WEIGHT_REGULAR,
        )
        prompt1.to_edge(
            RIGHT,
            buff=0.68,
        )
        prompt1.next_to(
            self.heading,
            DOWN,
            buff=0.34,
            aligned_edge=RIGHT,
        )

        x_hw = math(
            r"X=[x_{ij}]_{2\times3},\qquad x_{ij}=3i+2j",
            42,
            WHITE,
        ).move_to([
            -1.20,
            0.85,
            0,
        ])

        y_hw = math(
            r"Y=[y_{ij}]_{4\times4},\qquad "
            r"y_{ij}=\begin{cases}"
            r"1&|i-j|>1\\"
            r"-1&|i-j|\le1"
            r"\end{cases}",
            41,
            WHITE,
        ).move_to([
            -1.05,
            -0.55,
            0,
        ])

        self.show(
            prompt1,
            x_hw,
            y_hw,
        )

        self.stop(
            "H01_question",
            "homework",
        )

        # ========================================================
        # Homework 2
        # ========================================================
        self.clean(
            keep=(
                self.header,
                self.heading,
            )
        )

        self.homework(2)

        prompt2 = ar(
            "أوجد قيم المتغيرات",
            28,
            WHITE,
            WEIGHT_REGULAR,
        )
        prompt2.to_edge(
            RIGHT,
            buff=0.68,
        )
        prompt2.next_to(
            self.heading,
            DOWN,
            buff=0.34,
            aligned_edge=RIGHT,
        )

        variables2 = math(
            r"x,\ y,\ z,\ t,\ k",
            35,
            WHITE,
        )
        variables2.next_to(
            prompt2,
            LEFT,
            buff=0.18,
        )

        eq_hw = math(
            r"\begin{bmatrix}"
            r"x^2-1&5&3\\"
            r"4&y+2&t\\"
            r"k&0&z^2-4"
            r"\end{bmatrix}"
            r"="
            r"\begin{bmatrix}"
            r"8&5&3\\"
            r"4&10&t\\"
            r"k^2&0&5"
            r"\end{bmatrix}",
            40,
            WHITE,
        )
        eq_hw.move_to([
            0,
            -0.70,
            0,
        ])

        self.show(
            prompt2,
            variables2,
            eq_hw,
        )

        self.stop(
            "H02_question",
            "homework",
        )



    def entry_rule_application(self):
        entry_rule_application(self)
