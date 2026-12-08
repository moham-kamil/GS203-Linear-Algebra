# GS203 Linear Algebra

A university linear algebra lecture project built with Manim and Manim Slides.
This repository contains the authored lecture sequence and the shared framework
that draws equations, animates mathematical operations, and organizes interactive
teaching stops. The slides are primarily in Arabic with bilingual headings and
standard mathematical notation.

## Lecture excerpts

| Matrix reduction | Inverse by determinants |
| --- | --- |
| ![Pivot, row and column highlighted on an example matrix](docs/previews/02-02-pivot.png) | ![A two-by-two inverse derived on the lecture board](docs/previews/05-02-inverse.png) |
| [Lecture 2-2 excerpt](docs/previews/02-02-pivot.mp4) · [Scene](course/lecture_2_2.py) | [Lecture 5-2 excerpt](docs/previews/05-02-inverse.mp4) · [Scene](course/lecture_5_2.py) |

These are short renders of actual lecture sections. Full lecture rendering is optional.

## Course map

| Chapter | Lecture sources |
| --- | --- |
| Matrices | [1-1 Definitions](course/lecture_1_1.py), [1-2 Operations](course/lecture_1_2.py), [1-3 Transpose and trace](course/lecture_1_3.py), [1-4 Matrix types](course/lecture_1_4.py) |
| Reduction | [2-1 Elementary operations](course/lecture_2_1.py), [2-2 REF and RREF](course/lecture_2_2.py), [2-3 Rank](course/lecture_2_3.py) |
| Linear systems | [3-1 Matrix form](course/lecture_3_1.py), [3-2 Solution types](course/lecture_3_2.py) |
| Inverses | [4-1 Matrix inverse](course/lecture_4_1.py), [4-2 Inverse methods](course/lecture_4_2.py) |
| Determinants | [5-1 Determinants](course/lecture_5_1.py), [5-2 Applications](course/lecture_5_2.py) |

The public course includes chapters 1–5. Slide data needed at runtime is included.

## Quickstart

Use Python 3.12. On Ubuntu/Debian, install build tools, Cairo, Pango, FFmpeg,
and TeX Live with dvisvgm before installing the pinned Manim and Manim Slides
versions. See [build and QA instructions](docs/build.md).

```sh
python -m pip install -r course/requirements.txt
python coursectl.py build 2-2 --section pivot_row_column
```

The runner stages the lecture sources and the bundled framework together.
Generated videos, slide decks and QA output are written under `build/`. The
source files remain in the course directory.

## How the project fits together

- `course/lecture_*.py` defines the teaching sequences and selects the examples.
- `course/lecture_framework/` provides shared matrix components, row operations,
  LaTeX formatting, visual styling, and the Manim Slides lifecycle.
- `coursectl.py` supports a single topic, a complete lecture or the course,
  with video and interactive-slide export profiles.
- `docs/previews/` contains the two short lecture excerpts shown above.

The framework replays authored row operations using exact rational arithmetic
and renders the intermediate matrix states. Lectures control which steps to
show, how to group them, and where the instructor advances the presentation.

## Fonts and media

The project uses DejaVu Sans by default. You can supply the original Thmanyah
fonts locally as described in [build and QA instructions](docs/build.md). The
previews show the original lecture typography. The first lecture includes a
generated image for its pixel-matrix demonstration.
