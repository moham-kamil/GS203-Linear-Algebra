from __future__ import annotations

import json
import os
from pathlib import Path

from manim import *
from manim_slides import Slide
from .slide_policy import should_pause

from .visual_system import (
    ACCENT,
    MUTED,
    WARM,
    COEFFICIENT,
    WEIGHT_REGULAR,
    WEIGHT_BOLD,
    ar,
    en,
    math,
    rtl_text_box,
)
from .matrix_components import (
    uniform_row_box,
    uniform_col_box,
)
from .lecture_tools import LectureToolsMixin


class CourseLecture(LectureToolsMixin, Slide):
    """
    Permanent lecture shell.

    New lectures should inherit from this class and only provide:
      - lecture metadata
      - construct() section order
      - lecture-specific scene methods

    Stable visual behavior remains here.
    """

    COURSE_CODE = "MATH III – GS203"
    COURSE_AR = "رياضة 3"
    CHAPTER_AR = ""
    LECTURE_AR = ""
    LECTURE_EN = ""
    TITLE_AR = ""
    TITLE_EN = ""
    INSTRUCTOR_AR = "م. محمد كميل"

    # Previous and Replay use normal clips; avoid costly reverse-video generation.
    skip_reversing = True
    num_processes = 1

    def __init__(self, *args, **kwargs):
        # Isolate existing section-only QA renders from the complete decks.
        if os.getenv("LECTURE_SECTION"):
            kwargs.setdefault("output_folder", Path("slides_review"))
        super().__init__(*args, **kwargs)

    def setup(self):
        super().setup()
        self.slide_control = os.getenv("LECTURE_SLIDES", "1") != "0"
        self.teaching_holds = []
        self.topic = ""
        self.header = None
        self.heading = None
        self.stops = []

        self.qa_dir = os.getenv(
            "LECTURE_QA_DIR"
        )

        if self.qa_dir:
            Path(
                self.qa_dir
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

    # ========================================================
    # BASIC SCENE CONTROL
    # ========================================================
    def show(
        self,
        *mobs,
        time=0.45,
    ):
        self.play(
            *[
                FadeIn(m)
                for m in mobs
            ],
            run_time=time,
        )

    def stop(
        self,
        stage,
        purpose="explanation",
    ):
        """
        Named logical state for:
          - visual QA
          - selected Manim Slides teaching holds
          - screenshot manifests

        Only states selected in slide_policy.py create a teaching click.
        """
        self.wait(0.55)

        record = {
            "stage": stage,
            "purpose": purpose,
            "time": round(
                float(self.renderer.time),
                4,
            ),
            "animation_index":
                self.renderer.num_plays - 1,
        }

        if self.qa_dir:
            filename = (
                f"{len(self.stops)+1:03d}_{stage}.png"
            )

            self.renderer.camera.reset()
            self.renderer.camera.capture_mobjects(
                self.mobjects
            )

            self.renderer.camera.get_image().save(
                Path(self.qa_dir) / filename
            )

            record["image"] = filename

        self.stops.append(record)

        if self.qa_dir:
            (
                Path(self.qa_dir)
                / "states.json"
            ).write_text(
                json.dumps(
                    self.stops,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        if should_pause(self.LECTURE_EN, stage):
            self.teaching_pause(stage, purpose)

    def next_section(self, name="unnamed", **kwargs):
        """Keep original topic markers; Slide aliases this to next_slide otherwise."""
        self.topic = name
        Scene.next_section(self, name, **kwargs)

    def teaching_pause(self, stage, purpose="explanation"):
        """Zero-duration control marker at a fully rendered, stable state."""
        if not self.slide_control:
            return
        if self._current_animation <= self._start_animation:
            return
        record = {"stage": stage, "purpose": purpose, "topic": self.topic,
                  "animation_index": self.renderer.num_plays - 1,
                  "time": float(self.renderer.time), "slide_index": len(self._slides)}
        self.next_slide(notes=f"Continue from {stage} ({self.topic}).")
        self.teaching_holds.append(record)
        if self.qa_dir:
            filename = f"hold_{len(self.teaching_holds):03d}_{stage}.png"
            self.renderer.camera.reset()
            self.renderer.camera.capture_mobjects(self.mobjects)
            self.renderer.camera.get_image().save(Path(self.qa_dir) / filename)
            record["image"] = filename
            (Path(self.qa_dir) / "teaching_holds.json").write_text(
                json.dumps(self.teaching_holds, ensure_ascii=False, indent=2), encoding="utf-8")

    def teaching_loop(self, mob, stage, color=ACCENT):
        """A short condition pulse returns to exactly its starting state.

        First click enters repetition; the next exits at the cycle boundary.
        Never use this for writing, numerical results or changing matrix entries.
        """
        if not self.slide_control:
            return
        self.next_slide(loop=True, auto_next=True, notes=f"Condition loop: {stage}")
        self.play(Indicate(mob, color=color, scale_factor=1.08), run_time=0.8)
        self.wait(0.2)
        self.next_slide(notes=f"Continue after {stage}")
        self.teaching_holds.append({"stage": stage, "purpose": "condition loop",
            "topic": self.topic, "animation_index": self.renderer.num_plays - 1,
            "time": float(self.renderer.time), "slide_index": len(self._slides)-1,
            "loop": True})

    def clean(
        self,
        keep=(),
    ):
        retained = (
            [self.header]
            if self.header is not None
            else []
        )

        retained += list(keep)

        old_heading = self.heading

        old = [
            m
            for m in self.mobjects
            if all(
                m is not k
                for k in retained
            )
        ]

        if old:
            self.play(
                *[
                    FadeOut(m)
                    for m in old
                ],
                run_time=0.35,
            )

        if (
            old_heading is not None
            and any(
                old_heading is k
                for k in retained
            )
        ):
            self.heading = old_heading
        else:
            self.heading = None

    # ========================================================
    # FORMAL LECTURE IDENTITY
    # ========================================================
    def formal_intro(
        self,
        title_ar=None,
        title_en=None,
        lecture_ar=None,
        lecture_en=None,
        title_ar_size=52,
        title_en_size=45,
        title_scale=0.85,
        header_title_scale=0.30,
    ):
        """Play the standard bilingual title card and transform it into the header."""
        self.clean()

        title_ar = self.TITLE_AR if title_ar is None else title_ar
        title_en = self.TITLE_EN if title_en is None else title_en
        lecture_ar = self.LECTURE_AR if lecture_ar is None else lecture_ar
        lecture_en = self.LECTURE_EN if lecture_en is None else lecture_en

        chapter_mob = ar(self.CHAPTER_AR, 24, MUTED, WEIGHT_REGULAR)
        lecture_ar_mob = ar(lecture_ar, 27, ACCENT, WEIGHT_REGULAR)
        lecture_en_mob = en(lecture_en, 25, ACCENT, WEIGHT_REGULAR)
        title_ar_mob = ar(title_ar, title_ar_size, WHITE, WEIGHT_BOLD)
        title_en_mob = en(title_en, title_en_size, WHITE, WEIGHT_BOLD)
        self.fit_width(title_ar_mob, 6.15)
        self.fit_width(title_en_mob, 6.15)
        title_ar_mob.scale(title_scale)
        title_en_mob.scale(title_scale)

        course_mob = ar(f"{self.COURSE_AR} | {self.COURSE_CODE.split('–')[-1].strip()}", 31, WHITE)
        instructor_mob = ar(self.INSTRUCTOR_AR, 29, MUTED, WEIGHT_REGULAR)
        chapter_mob.move_to([0, 2.25, 0])

        lecture_y, title_y = 0.92, 0.02
        from .visual_system import place_back_to_back, start_from_center
        place_back_to_back(lecture_ar_mob, lecture_en_mob, lecture_y, gap=0.28)
        place_back_to_back(title_ar_mob, title_en_mob, title_y, gap=0.34)
        targets = [mob.get_center().copy() for mob in (
            lecture_ar_mob, lecture_en_mob, title_ar_mob, title_en_mob
        )]
        course_mob.move_to([0, -1.40, 0])
        instructor_mob.move_to([0, -2.04, 0])
        seam = Line([0, -0.52, 0], [0, 1.40, 0], color=MUTED, stroke_width=1.0).set_opacity(0.16)

        self.play(FadeIn(chapter_mob), run_time=0.55)
        for mob, side, y in (
            (lecture_ar_mob, "ar", lecture_y),
            (lecture_en_mob, "en", lecture_y),
            (title_ar_mob, "ar", title_y),
            (title_en_mob, "en", title_y),
        ):
            start_from_center(mob, side, y)
        self.play(
            Create(seam),
            *[mob.animate.move_to(target).set_opacity(1) for mob, target in zip(
                (lecture_ar_mob, lecture_en_mob, title_ar_mob, title_en_mob), targets
            )],
            run_time=0.90,
        )
        self.play(FadeIn(course_mob), FadeIn(instructor_mob), run_time=0.60)
        self.stop("I01_intro")

        divider = Line([-6.65, 2.80, 0], [6.65, 2.80, 0], stroke_width=0.9, color=MUTED).set_opacity(0.16)
        chapter_target = chapter_mob.copy().scale(0.72).to_corner(UR, buff=0.45).set_y(3.42)
        lecture_target = lecture_ar_mob.copy().scale(0.72)
        title_target = title_ar_mob.copy().scale(header_title_scale / title_scale)
        dash_target = en("—", 18, MUTED, WEIGHT_REGULAR)
        right_line = VGroup(title_target, dash_target, lecture_target).arrange(RIGHT, buff=0.16)
        right_line.to_edge(RIGHT, buff=0.45).set_y(3.08)
        course_target = course_mob.copy().scale(0.55).to_edge(LEFT, buff=0.45).set_y(3.42)
        instructor_target = instructor_mob.copy().scale(0.58).to_edge(LEFT, buff=0.45).set_y(3.08)
        dash_target.set_opacity(0)
        self.add(dash_target)
        self.play(
            FadeOut(lecture_en_mob), FadeOut(title_en_mob), FadeOut(seam),
            chapter_mob.animate.scale(0.72).move_to(chapter_target),
            lecture_ar_mob.animate.scale(0.72).move_to(lecture_target),
            title_ar_mob.animate.scale(header_title_scale / title_scale).move_to(title_target),
            course_mob.animate.scale(0.55).move_to(course_target),
            instructor_mob.animate.scale(0.58).move_to(instructor_target),
            dash_target.animate.set_opacity(1), Create(divider), run_time=1.15,
        )

        self.header = VGroup(
            VGroup(course_mob, instructor_mob),
            VGroup(chapter_mob, VGroup(title_ar_mob, dash_target, lecture_ar_mob)),
            divider,
        ).set_z_index(20)
        self.remove(
            chapter_mob, lecture_ar_mob, title_ar_mob, course_mob,
            instructor_mob, dash_target, divider,
        )
        self.add(self.header)
        self.stop("I02_header")
        return self.header

    # ========================================================
    # CONTENT-TYPE HEADINGS
    # ========================================================
    def title(
        self,
        title_ar,
    ):
        section_title_ar = ar(
            title_ar,
            32,
            ACCENT,
            WEIGHT_BOLD,
        )

        section_title_ar.to_edge(
            RIGHT,
            buff=0.68,
        ).set_y(
            2.38
        )

        if (
            self.heading is not None
            and self.heading in self.mobjects
        ):
            self.play(
                ReplacementTransform(
                    self.heading,
                    section_title_ar,
                ),
                run_time=0.3,
            )
        else:
            self.show(
                section_title_ar,
                time=0.3,
            )

        self.heading = section_title_ar
        return section_title_ar

    def definition(self, t):
        return self.title(t)

    def example(self, n, t):
        return self.title(
            f"مثال {n} — {t}"
        )

    def application(self, n):
        return self.title(
            f"تطبيق {n}"
        )

    def exercise(self, n):
        return self.title(
            f"تمرين {n}"
        )

    def theory(self):
        return self.title(
            "اختبار نظري"
        )

    def homework(self, n):
        return self.title(
            f"الواجب المنزلي — واجب {n}"
        )

    # ========================================================
    # REUSABLE EXPLANATION COMPONENTS
    # ========================================================
    def pulse(
        self,
        mob,
        color=ACCENT,
    ):
        self.play(
            Indicate(
                mob,
                color=color,
                scale_factor=1.03,
            ),
            run_time=0.65,
        )

    def definition_note(
        self,
        text_ar,
        size=27,
        max_width=5.15,
        max_height=2.20,
        buff=0.34,
    ):
        """
        Stable definition style:
        Arabic remains plain MarkupText/Pango.
        MathTex is kept separate unless a scene explicitly requires it.
        """
        block = rtl_text_box(
            text_ar,
            max_width=max_width,
            max_height=max_height,
            font_size=size,
            min_font_size=max(
                22,
                size - 4,
            ),
            color=WHITE,
            line_spacing=0.16,
        )

        block.to_edge(
            RIGHT,
            buff=0.68,
        )

        block.next_to(
            self.heading,
            DOWN,
            buff=buff,
            aligned_edge=RIGHT,
        )

        return block

    # ========================================================
    # MATRIX INDEXING SYSTEM
    # ========================================================
    def matrix_axis_indices(
        self,
        m,
        row_labels=None,
        col_labels=None,
        size=25,
    ):
        if row_labels is None:
            row_labels = [
                str(i + 1)
                for i in range(m.nrows)
            ]

        if col_labels is None:
            col_labels = [
                str(j + 1)
                for j in range(m.ncols)
            ]

        rows = VGroup()

        for i, label in enumerate(
            row_labels
        ):
            mob = math(
                label,
                size,
                WARM,
            )

            mob.move_to([
                m.brackets.get_left()[0] - 0.31,
                m.row(i).get_center()[1],
                0,
            ])

            rows.add(mob)

        cols = VGroup()

        for j, label in enumerate(
            col_labels
        ):
            mob = math(
                label,
                size,
                ACCENT,
            )

            mob.move_to([
                m.col(j).get_center()[0],
                m.brackets.get_top()[1] + 0.28,
                0,
            ])

            cols.add(mob)

        return rows, cols

    def locate(
        self,
        m,
        i,
        j,
    ):
        guides = VGroup(
            uniform_row_box(
                m,
                i,
                WARM,
            ),
            uniform_col_box(
                m,
                j,
                ACCENT,
            ),
            SurroundingRectangle(
                m.cell(i, j),
                color=COEFFICIENT,
                stroke_width=2.0,
                buff=0.06,
            ),
        )

        self.show(
            guides,
            time=0.3,
        )

        self.play(
            Indicate(
                m.cell(i, j),
                color=COEFFICIENT,
                scale_factor=1.08,
            ),
            run_time=0.60,
        )

        return guides

    def slide_locate(
        self,
        m,
        i,
        j,
        guides=None,
        pulse=True,
    ):
        new_row = uniform_row_box(
            m,
            i,
            WARM,
        )

        new_col = uniform_col_box(
            m,
            j,
            ACCENT,
        )

        new_cell = SurroundingRectangle(
            m.cell(i, j),
            color=COEFFICIENT,
            stroke_width=2.0,
            buff=0.06,
        )

        if guides is None:
            guides = VGroup(
                new_row,
                new_col,
                new_cell,
            )

            self.play(
                Create(guides[0]),
                Create(guides[1]),
                Create(guides[2]),
                run_time=0.38,
            )
        else:
            self.play(
                Transform(
                    guides[0],
                    new_row,
                ),
                Transform(
                    guides[1],
                    new_col,
                ),
                Transform(
                    guides[2],
                    new_cell,
                ),
                run_time=0.52,
                rate_func=smooth,
            )

        if pulse:
            self.play(
                Indicate(
                    m.cell(i, j),
                    color=COEFFICIENT,
                    scale_factor=1.08,
                ),
                run_time=0.42,
            )

        return guides

    # ========================================================
    # PERMANENT HEADER
    # ========================================================
    def header_template(self):
        right = VGroup(
            ar(
                self.CHAPTER_AR,
                17,
                MUTED,
                WEIGHT_REGULAR,
            ),
            ar(
                self.LECTURE_AR,
                21,
                WHITE,
                WEIGHT_REGULAR,
            ),
        )

        right.arrange(
            DOWN,
            aligned_edge=RIGHT,
            buff=0.12,
        ).to_corner(
            UR,
            buff=0.45,
        )

        course = VGroup(
            Text(
                f"{self.COURSE_CODE} |",
                font_size=17,
                color=MUTED,
            ),
            ar(
                self.COURSE_AR,
                17,
                MUTED,
            ),
        ).arrange(
            RIGHT,
            buff=0.18,
        )

        left = VGroup(
            course,
            ar(
                self.INSTRUCTOR_AR,
                17,
                MUTED,
                WEIGHT_REGULAR,
            ),
        )

        left.arrange(
            DOWN,
            aligned_edge=LEFT,
            buff=0.12,
        ).to_corner(
            UL,
            buff=0.45,
        )

        divider = Line(
            [-6.65, 2.80, 0],
            [6.65, 2.80, 0],
            stroke_width=0.9,
            color=MUTED,
            stroke_opacity=0.16,
        )

        return VGroup(
            left,
            right,
            divider,
        ).set_z_index(20)
