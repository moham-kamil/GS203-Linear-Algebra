"""Click boundaries for reduction lectures; lecture 2-1 remains recorded/unchanged."""
import re


def compact_reduction_hold(stage):
    """Keep copy, non-unit multiplication, and completed-operation boundaries.

    Preparatory explanations/guides travel with the next operation. Word
    groups still copy only once. Final form checks travel with the result.
    Exercise title entrance and move to the corner share one segment.
    """
    return not (
        stage == 'EX_section'
        or re.search(r'_step_\d+_selected$', stage)
        or re.search(r'_group_\d+_operations$', stage)
        or re.search(r'_explanation_\d+$', stage)
        or re.search(r'^(?:E\d+|APP\d+)_pivot_\d+$', stage)
        or re.search(r'_verify_\d+_', stage)
    )
