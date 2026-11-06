"""Back-compat re-exports — use ``formulation.spine_slot_soup`` (STEPT_decision_g)."""

from formulation.spine_slot_soup import (  # noqa: F401
    DEFAULT_MAX_FILLS_PER_ITER,
    DEFAULT_MAX_ITERS,
    DEFAULT_MAX_PREFIX_TOKENS,
    DEFAULT_MIN_NEXT_TYPES,
    DEFAULT_MIN_SUPPORT,
    LOGICAL_LEFT_CANDIDATES,
    METRICS_NAME,
    STEP_ID,
    apply_left_fills,
    fill_auto_safe,
    is_auto_safe_frame_left as is_auto_safe_left,
    iterate_frame_lefts as iterate_after_lefts,
    propose_frame_lefts as propose_after_lefts,
)

LOGICAL_CANDIDATES = LOGICAL_LEFT_CANDIDATES
METRICS_NAME = "after_transition_left_metrics"
