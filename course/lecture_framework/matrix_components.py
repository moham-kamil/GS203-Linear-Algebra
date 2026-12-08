from __future__ import annotations

import numpy as np
from manim import *

from .visual_system import (
    ACCENT,
    WARM,
    COEFFICIENT,
    at,
    math,
)


def bracket_pair(left, right, bottom, top, color=WHITE):
    outlines = (
        [
            [left + 0.14, top, 0],
            [left, top, 0],
            [left, bottom, 0],
            [left + 0.14, bottom, 0],
        ],
        [
            [right - 0.14, top, 0],
            [right, top, 0],
            [right, bottom, 0],
            [right - 0.14, bottom, 0],
        ],
    )

    return VGroup(
        *[
            VGroup(
                *[
                    Line(
                        a,
                        b,
                        color=color,
                        stroke_width=2.1,
                    )
                    for a, b in zip(points, points[1:])
                ]
            )
            for points in outlines
        ]
    )


class EntryMatrix(VGroup):
    """
    Course matrix primitive.

    Every entry remains individually addressable through:
      cell(i,j), row(i), col(j)

    This is the permanent basis for indexing, extraction,
    highlighting, deletion and matrix transformations.
    """

    def __init__(
        self,
        values,
        size=44,
        h_buff=0.60,
        v_buff=0.50,
        color=WHITE,
        compact_fractions=True,
    ):
        self.values = [
            [str(v) for v in row]
            for row in values
        ]

        self.nrows = len(values)
        self.ncols = len(values[0])

        self.cells = [
            [
                math(
                    str(v),
                    size,
                    color,
                    compact_fractions=compact_fractions,
                )
                for v in row
            ]
            for row in values
        ]

        col_w = [
            max(
                self.cells[i][j].width
                for i in range(self.nrows)
            )
            for j in range(self.ncols)
        ]

        row_h = [
            max(c.height for c in row)
            for row in self.cells
        ]

        xs = np.cumsum(
            [0] + [
                w + h_buff
                for w in col_w[:-1]
            ]
        )

        ys = -np.cumsum(
            [0] + [
                h + v_buff
                for h in row_h[:-1]
            ]
        )

        self.entries = VGroup(
            *[
                at(
                    c,
                    xs[j] + col_w[j] / 2,
                    ys[i] - row_h[i] / 2,
                )
                for i, row in enumerate(self.cells)
                for j, c in enumerate(row)
            ]
        )

        self.entries.move_to(ORIGIN)

        self.brackets = bracket_pair(
            self.entries.get_left()[0] - 0.23,
            self.entries.get_right()[0] + 0.23,
            self.entries.get_bottom()[1] - 0.14,
            self.entries.get_top()[1] + 0.14,
        )

        super().__init__(
            self.entries,
            self.brackets,
        )

    def row(self, i):
        return VGroup(*self.cells[i])

    def col(self, j):
        return VGroup(
            *[
                row[j]
                for row in self.cells
            ]
        )

    def cell(self, i, j):
        return self.cells[i][j]


def matrix(values, x=0, y=-0.2, **kwargs):
    return at(
        EntryMatrix(
            values,
            **kwargs,
        ),
        x,
        y,
    )


# ============================================================
# PERMANENT ROW / COLUMN HIGHLIGHT GEOMETRY
# ============================================================
def _row_box_common_width(m):
    left = m.brackets.get_left()[0] + 0.09
    right = m.brackets.get_right()[0] - 0.09
    return right - left


def _row_box_height(m, i):
    row = m.row(i)

    top = m.brackets.get_top()[1] - 0.08
    bottom = m.brackets.get_bottom()[1] + 0.08
    y = row.get_center()[1]

    safe_limits = [
        2 * (top - y),
        2 * (y - bottom),
    ]

    if i > 0:
        y_prev = m.row(i - 1).get_center()[1]
        safe_limits.append(
            abs(y_prev - y) * 0.84
        )

    if i < m.nrows - 1:
        y_next = m.row(i + 1).get_center()[1]
        safe_limits.append(
            abs(y - y_next) * 0.84
        )

    desired = row.height + 0.12
    safe = min(safe_limits)

    return max(
        0.14,
        min(desired, safe),
    )


def _col_box_common_height(m):
    top = m.brackets.get_top()[1] - 0.09
    bottom = m.brackets.get_bottom()[1] + 0.09
    return top - bottom


def _col_box_width(m, j):
    col = m.col(j)

    left = m.brackets.get_left()[0] + 0.08
    right = m.brackets.get_right()[0] - 0.08
    x = col.get_center()[0]

    safe_limits = [
        2 * (x - left),
        2 * (right - x),
    ]

    if j > 0:
        x_prev = m.col(j - 1).get_center()[0]
        safe_limits.append(
            abs(x - x_prev) * 0.84
        )

    if j < m.ncols - 1:
        x_next = m.col(j + 1).get_center()[0]
        safe_limits.append(
            abs(x_next - x) * 0.84
        )

    desired = col.width + 0.14
    safe = min(safe_limits)

    return max(
        0.14,
        min(desired, safe),
    )


def uniform_row_box(
    m,
    i,
    color=WARM,
):
    """
    All row boxes in one matrix use equal WIDTH
    and stay inside the brackets.
    """
    left = m.brackets.get_left()[0] + 0.09
    right = m.brackets.get_right()[0] - 0.09

    box = Rectangle(
        width=_row_box_common_width(m),
        height=_row_box_height(m, i),
        color=color,
        stroke_width=2.0,
        fill_color=color,
        fill_opacity=0.045,
    )

    box.move_to([
        (left + right) / 2,
        m.row(i).get_center()[1],
        0,
    ])

    return box


def uniform_col_box(
    m,
    j,
    color=ACCENT,
):
    """
    All column boxes in one matrix use equal HEIGHT
    and stay inside the brackets.
    """
    top = m.brackets.get_top()[1] - 0.09
    bottom = m.brackets.get_bottom()[1] + 0.09

    box = Rectangle(
        width=_col_box_width(m, j),
        height=_col_box_common_height(m),
        color=color,
        stroke_width=2.0,
        fill_color=color,
        fill_opacity=0.045,
    )

    box.move_to([
        m.col(j).get_center()[0],
        (top + bottom) / 2,
        0,
    ])

    return box


def labeled_matrix(name, values, **kwargs):
    m = EntryMatrix(
        values,
        **kwargs,
    )

    label = math(
        name + "="
    ).next_to(
        m,
        LEFT,
        buff=0.28,
    )

    return VGroup(
        label,
        m,
    ), m


def result(tex, y=-2.65, size=40):
    equation = at(
        math(
            tex,
            size,
        ),
        0,
        y,
    )

    box = SurroundingRectangle(
        equation,
        color=ACCENT,
        stroke_width=1.5,
        buff=0.20,
    )

    return VGroup(
        equation,
        box,
    )


def highlight(
    mob,
    color=ACCENT,
    buff=0.12,
):
    return SurroundingRectangle(
        mob,
        color=color,
        stroke_width=2,
        buff=buff,
        fill_color=color,
        fill_opacity=0.045,
    )
