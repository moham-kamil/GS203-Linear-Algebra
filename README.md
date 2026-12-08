# GS203 Linear Algebra

**Arabic-language linear algebra lectures, built with Manim and Manim Slides.**

GS203 brings together 13 animated lectures that progress from matrix notation
and operations to row reduction, linear systems, inverses, and determinants.
The lessons connect symbolic calculations with visual explanations: rows become
columns, elimination steps change one part of a matrix at a time, and intersecting
planes give a geometric picture of a solution set.

The repository includes the lecture sources and the shared Python framework that
powers them. Each lecture defines its own examples and teaching sequence. The
framework handles typesetting, animation, and the points where an instructor
can advance an interactive slide deck.

[Course map](#course-map) · [How the project works](#how-the-project-works) · [Quickstart](#quickstart) · [Verification](#verification)

## Animated lecture gallery

| Geometry of a unique solution · 3-2 | Geometry of infinitely many solutions · 3-2 |
| --- | --- |
| ![Two lines intersect at a point and three planes reveal a common point](docs/previews/03-02-plane-intersection-thmanyah.gif) | ![Planes meet along a line before moving into a coincident configuration](docs/previews/03-02-common-line-thmanyah.gif) |
| [Source](course/lecture_3_2.py) · `unique` | [Source](course/lecture_3_2.py) · `infinite` |

| Matrix transpose · 1-3 | Gaussian elimination flowchart · 2-2 |
| --- | --- |
| ![Rows move into their matching columns as a matrix is transposed](docs/previews/01-03-transpose-thmanyah.gif) | ![A flowchart highlights the active step beside the matrix being reduced](docs/previews/02-02-gauss-flowchart-thmanyah.gif) |
| [Source](course/lecture_1_3.py) · `transpose_definition` | [Source](course/lecture_2_2.py) · `gauss_algorithm` |

| Inverse by row reduction · 4-1 | Cofactor expansion · 5-1 |
| --- | --- |
| ![An augmented matrix illustrates how row operations extract the inverse](docs/previews/04-01-augmented-inverse-thmanyah.gif) | ![Row and column highlights isolate a minor and its cofactor sign](docs/previews/05-01-cofactor-thmanyah.gif) |
| [Source](course/lecture_4_1.py) · `augmented_method` | [Source](course/lecture_5_1.py) · `cofactor_diagram` |

| Cramer's rule · 5-2 | Inverse of a 2 × 2 matrix · 5-2 |
| --- | --- |
| ![A coefficient column is replaced by the right-hand side in Cramer's rule](docs/previews/05-02-cramer-thmanyah.gif) | ![Diagonal entries swap and off-diagonal signs change in the two-by-two inverse formula](docs/previews/05-02-inverse-thmanyah.gif) |
| [Source](course/lecture_5_2.py) · `cramer_diagram` | [Source](course/lecture_5_2.py) · [MP4](docs/previews/05-02-inverse.mp4) |

Each loop is a short excerpt from the linked lecture. The [pivot-row and
pivot-column video](docs/previews/02-02-pivot.mp4) is also available.

## Course map

| Chapter | Lectures |
| --- | --- |
| Matrices | [1-1 Definitions](course/lecture_1_1.py), [1-2 Operations](course/lecture_1_2.py), [1-3 Transpose and trace](course/lecture_1_3.py), [1-4 Matrix types](course/lecture_1_4.py) |
| Reduction | [2-1 Elementary operations](course/lecture_2_1.py), [2-2 REF and RREF](course/lecture_2_2.py), [2-3 Rank](course/lecture_2_3.py) |
| Linear systems | [3-1 Matrix form](course/lecture_3_1.py), [3-2 Solution types](course/lecture_3_2.py) |
| Inverses | [4-1 Matrix inverse](course/lecture_4_1.py), [4-2 Inverse methods](course/lecture_4_2.py) |
| Determinants | [5-1 Determinants](course/lecture_5_1.py), [5-2 Applications](course/lecture_5_2.py) |

## How the project works

```mermaid
flowchart LR
    A["Lecture code and slide data"] --> B["Shared teaching framework"]
    B --> C["Manim scene"]
    C --> D["Video"]
    C --> E["Interactive slide deck"]
```

| Layer | Role |
| --- | --- |
| [Lecture registry](lectures.json) and [scene sources](course/) | Maps lecture IDs to scene classes and records which lectures support section builds. Each scene owns its examples, teaching order, and pacing. |
| [Slide data](course/source_sheets/) | Keeps the structured text and matrices read by the scenes at runtime. |
| [Matrix components](course/lecture_framework/matrix_components.py) and [visual system](course/lecture_framework/visual_system.py) | Handle addressable matrix entries, brackets, highlights, Arabic and English text, and LaTeX notation. |
| [Row operations](course/lecture_framework/elementary_operations.py) and [reduction](course/lecture_framework/reduction.py) | Compute intermediate matrix states with exact rational arithmetic and animate the author's chosen operations. |
| [Lecture base](course/lecture_framework/lecture_base.py) and [slide policy](course/lecture_framework/slide_policy.py) | Provide recurring layouts, named checkpoints, and instructor-controlled pauses. Topic-specific classes extend the base for [systems](course/lecture_framework/linear_systems.py), [inverses](course/lecture_framework/inverse_teaching.py), and [determinants](course/lecture_framework/determinant_teaching.py). |
| [Build runner](coursectl.py) | Looks up the scene, stages a working copy, runs Manim, and collects media, optional slide decks, and QA output under `build/`. |

**Trace an example.** In [Lecture 2-2](course/lecture_2_2.py), the scene reads matrix
data and specifies row swaps, scalings, and additions. The reduction module
replays those operations with Python's `Fraction`, so intermediate entries stay
exact. The shared components then animate the relevant cells and operation
labels. The lecture controls how steps are grouped and when the instructor
advances. The Gaussian elimination excerpt shows the flowchart and matrix working in sync.

## Quickstart

Use Python 3.12. Install the [system dependencies](docs/build.md) first, including
Cairo, Pango, FFmpeg, and TeX Live with dvisvgm. From the repository root:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r course/requirements.txt
python tools/check_course.py
python coursectl.py build 2-2 --section pivot_row_column
```

The last command renders the pivot excerpt as a preview. To build a short
interactive deck instead:

```sh
python coursectl.py build 5-2 --section two_by_two --mode slides
```

| Option | What it does |
| --- | --- |
| `--section <name>` | Renders a named section of a supported lecture. See the scene source for section names. |
| `--mode video` / `--mode slides` | Builds a video or adds a Manim Slides deck. Video is the default. |
| `--profile preview` / `720p` / `final` | Selects 480p30, 720p30, or 1080p60. |
| Omit `--section` | Renders the entire selected lecture. |

Output goes to `build/<lecture>/<section-or-full>/<mode>/<profile>/`. The
[build guide](docs/build.md) explains where to find the deck and how to open it.

## Verification

GitHub Actions compiles the Python sources and imports every registered scene
class. Run `python tools/check_course.py` to repeat the import check locally.
The import check covers scene discovery and dependencies. The gallery excerpts
were rendered and visually checked separately.

## Fonts and media

The public build defaults to DejaVu Sans. The gallery uses the original Thmanyah typography. To use the original Thmanyah fonts in your own
build, [supply the font files locally](docs/build.md#fonts). The first lecture
uses a bundled generated image for its pixel-matrix demonstration.
