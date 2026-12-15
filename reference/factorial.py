"""Reference contracts and statistics for the matched-ESMM PTD factorial.

The production runtime is deliberately private.  This module fixes the public
execution matrix, context-ablation boundary, admitted private-row shape, and
paired analysis without containing data locations or behavioral identifiers.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import math
import random
import re
from statistics import fmean
from typing import Any, Mapping, Sequence


TEACHERS = ("esmm_item_only", "esmm_session_context")
AGGREGATIONS = ("max_descendant", "true_sum_mass")
SEARCH_WIDTHS = (600, 1200)
SEEDS = (16630, 16631, 16632)
CONTEXT_MASK = "__FIXED_CONTEXT_MASK__"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class TeacherCheckpoint:
    key: str
    teacher: str
    seed: int


@dataclass(frozen=True)
class StudentFit:
    key: str
    teacher: str
    aggregation: str
    seed: int
    teacher_checkpoint_key: str


@dataclass(frozen=True)
class EvaluationCell:
    key: str
    teacher: str
    aggregation: str
    search_width: int
    seed: int
    teacher_checkpoint_key: str
    student_fit_key: str


def build_execution_matrix() -> dict[str, list[dict[str, Any]]]:
    """Return the exact 6-checkpoint, 12-fit, and 24-evaluation matrix."""

    checkpoints = [
        TeacherCheckpoint(
            key=f"teacher/{teacher}/seed-{seed}", teacher=teacher, seed=seed
        )
        for teacher in TEACHERS
        for seed in SEEDS
    ]
    fits = [
        StudentFit(
            key=f"student/{teacher}/{aggregation}/seed-{seed}",
            teacher=teacher,
            aggregation=aggregation,
            seed=seed,
            teacher_checkpoint_key=f"teacher/{teacher}/seed-{seed}",
        )
        for teacher in TEACHERS
        for aggregation in AGGREGATIONS
        for seed in SEEDS
    ]
    cells = [
        EvaluationCell(
            key=f"evaluation/{teacher}/{aggregation}/width-{width}/seed-{seed}",
            teacher=teacher,
            aggregation=aggregation,
            search_width=width,
            seed=seed,
            teacher_checkpoint_key=f"teacher/{teacher}/seed-{seed}",
            student_fit_key=f"student/{teacher}/{aggregation}/seed-{seed}",
        )
        for teacher in TEACHERS
        for aggregation in AGGREGATIONS
        for width in SEARCH_WIDTHS
        for seed in SEEDS
    ]
    return {
        "teacher_checkpoints": [asdict(value) for value in checkpoints],
        "student_fits": [asdict(value) for value in fits],
        "evaluation_cells": [asdict(value) for value in cells],
    }


def project_teacher_inputs(
    teacher: str,
    *,
    item_features: Sequence[float],
    strictly_earlier_history: Sequence[str],
) -> dict[str, tuple[float, ...] | tuple[str, ...]]:
    """Apply the registered context boundary before teacher inference.

    The item-only arm receives one constant token and cannot observe session ID,
    request time, history length, or any other session-derived value.
    """

    if teacher not in TEACHERS:
        raise ValueError(f"unknown teacher: {teacher}")
    normalized_items = tuple(float(value) for value in item_features)
    if not normalized_items or any(not math.isfinite(value) for value in normalized_items):
        raise ValueError("item_features must be nonempty and finite")
    history = tuple(strictly_earlier_history)
    if any(not isinstance(item, str) or not item for item in history):
        raise ValueError("history items must be nonempty strings")
    projected_history = (CONTEXT_MASK,) if teacher == "esmm_item_only" else history
    if teacher == "esmm_session_context" and len(projected_history) < 5:
        raise ValueError("contextual teacher requires at least five earlier events")
    return {"item_features": normalized_items, "history_tokens": projected_history}


def esmm_joint_probability(
    click_probability: float, post_click_purchase_probability: float
) -> float:
    """Compute the registered uncalibrated ESMM joint purchase score."""

    values = (float(click_probability), float(post_click_purchase_probability))
    if any(not math.isfinite(value) or not 0.0 <= value <= 1.0 for value in values):
        raise ValueError("ESMM probabilities must be finite and in [0, 1]")
    return values[0] * values[1]


def platt_calibrate_joint_probability(
    probability: float, *, slope: float, intercept: float, epsilon: float = 1e-12
) -> float:
    """Apply the common train-only calibration interface to a joint score."""

    probability = float(probability)
    slope = float(slope)
    intercept = float(intercept)
    if not 0.0 <= probability <= 1.0 or not all(
        math.isfinite(value) for value in (probability, slope, intercept)
    ):
        raise ValueError("calibration inputs must be finite probabilities/parameters")
    if not 0.0 < epsilon < 0.5:
        raise ValueError("epsilon must lie in (0, 0.5)")
    clipped = min(1.0 - epsilon, max(epsilon, probability))
    logit = math.log(clipped / (1.0 - clipped))
    transformed = slope * logit + intercept
    if transformed >= 0.0:
        return 1.0 / (1.0 + math.exp(-transformed))
    exp_value = math.exp(transformed)
    return exp_value / (1.0 + exp_value)


PRIVATE_ROW_FIELDS = {
    "schema_version",
    "split",
    "analysis_unit_hash",
    "teacher",
    "aggregation",
    "search_width",
    "seed",
    "purchase_recall_at_600",
    "first_prune_correct_purchase_path_survival",
    "paired_candidate_jaccard",
    "candidate_set_sha256",
    "teacher_checkpoint_sha256",
    "student_checkpoint_sha256",
    "input_manifest_sha256",
    "tree_sha256",
    "evaluation_code_sha256",
    "latency_ms",
    "peak_accelerator_memory_bytes",
    "terminal_status",
}


def _require_digest(value: Any, name: str) -> str:
    if not isinstance(value, str) or HEX64.fullmatch(value) is None:
        raise ValueError(f"{name} must be a lowercase SHA-256 digest")
    return value


def _require_metric(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    normalized = float(value)
    if not math.isfinite(normalized) or not 0.0 <= normalized <= 1.0:
        raise ValueError(f"{name} must be finite and in [0, 1]")
    return normalized


def validate_private_rows(
    rows: Sequence[Mapping[str, Any]], *, expected_split: str
) -> list[dict[str, Any]]:
    """Fail closed on malformed, unpaired, mutable, or mixed-runtime rows."""

    if not rows:
        raise ValueError("private rows must not be empty")
    normalized: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str, int, int]] = set()
    by_unit: dict[str, set[tuple[str, str, int, int]]] = {}
    checkpoint_by_teacher_seed: dict[tuple[str, int], str] = {}
    student_by_fit: dict[tuple[str, str, int], str] = {}
    immutable_values = {
        "input_manifest_sha256": set(),
        "tree_sha256": set(),
        "evaluation_code_sha256": set(),
    }

    for index, source in enumerate(rows):
        row = dict(source)
        if set(row) != PRIVATE_ROW_FIELDS:
            raise ValueError(f"row {index} fields differ from private-row contract")
        if row["schema_version"] != "ptd_factorial_private_row_v1":
            raise ValueError(f"row {index} schema version mismatch")
        if row["split"] != expected_split:
            raise ValueError(f"row {index} split mismatch")
        unit = _require_digest(row["analysis_unit_hash"], "analysis_unit_hash")
        teacher = row["teacher"]
        aggregation = row["aggregation"]
        width = row["search_width"]
        seed = row["seed"]
        if teacher not in TEACHERS or aggregation not in AGGREGATIONS:
            raise ValueError(f"row {index} has an unknown factor level")
        if width not in SEARCH_WIDTHS or seed not in SEEDS:
            raise ValueError(f"row {index} has an unknown width or seed")
        if row["terminal_status"] != "complete":
            raise ValueError("only complete rows may enter analysis")
        row["purchase_recall_at_600"] = _require_metric(
            row["purchase_recall_at_600"], "purchase_recall_at_600"
        )
        row["first_prune_correct_purchase_path_survival"] = _require_metric(
            row["first_prune_correct_purchase_path_survival"],
            "first_prune_correct_purchase_path_survival",
        )
        row["paired_candidate_jaccard"] = _require_metric(
            row["paired_candidate_jaccard"], "paired_candidate_jaccard"
        )
        for name in (
            "candidate_set_sha256",
            "teacher_checkpoint_sha256",
            "student_checkpoint_sha256",
            "input_manifest_sha256",
            "tree_sha256",
            "evaluation_code_sha256",
        ):
            row[name] = _require_digest(row[name], name)
        latency = row["latency_ms"]
        memory = row["peak_accelerator_memory_bytes"]
        if (
            isinstance(latency, bool)
            or not isinstance(latency, (int, float))
            or not math.isfinite(float(latency))
            or float(latency) < 0.0
        ):
            raise ValueError("latency_ms must be finite and nonnegative")
        if isinstance(memory, bool) or not isinstance(memory, int) or memory < 0:
            raise ValueError("peak_accelerator_memory_bytes must be a nonnegative integer")

        key = (unit, teacher, aggregation, width, seed)
        if key in seen:
            raise ValueError(f"duplicate private row: {key}")
        seen.add(key)
        by_unit.setdefault(unit, set()).add((teacher, aggregation, width, seed))

        teacher_key = (teacher, seed)
        observed_teacher = row["teacher_checkpoint_sha256"]
        if teacher_key in checkpoint_by_teacher_seed and (
            checkpoint_by_teacher_seed[teacher_key] != observed_teacher
        ):
            raise ValueError("teacher checkpoint changed across aggregation or width")
        checkpoint_by_teacher_seed[teacher_key] = observed_teacher

        fit_key = (teacher, aggregation, seed)
        observed_student = row["student_checkpoint_sha256"]
        if fit_key in student_by_fit and student_by_fit[fit_key] != observed_student:
            raise ValueError("student checkpoint changed across search widths")
        student_by_fit[fit_key] = observed_student
        for name in immutable_values:
            immutable_values[name].add(row[name])
        normalized.append(row)

    expected = {
        (teacher, aggregation, width, seed)
        for teacher in TEACHERS
        for aggregation in AGGREGATIONS
        for width in SEARCH_WIDTHS
        for seed in SEEDS
    }
    for unit, observed in by_unit.items():
        if observed != expected:
            raise ValueError(f"analysis unit {unit} lacks the complete 24-cell matrix")
    overlap_by_pair: dict[tuple[str, str, int, int], float] = {}
    for row in normalized:
        overlap_key = (
            row["analysis_unit_hash"],
            row["teacher"],
            row["search_width"],
            row["seed"],
        )
        observed_overlap = row["paired_candidate_jaccard"]
        if (
            overlap_key in overlap_by_pair
            and overlap_by_pair[overlap_key] != observed_overlap
        ):
            raise ValueError("paired candidate overlap differs across aggregation arms")
        overlap_by_pair[overlap_key] = observed_overlap
    for name, values in immutable_values.items():
        if len(values) != 1:
            raise ValueError(f"{name} changed within the admitted rows")
    return normalized


def percentile(values: Sequence[float], probability: float) -> float:
    if not values or not 0.0 <= probability <= 1.0:
        raise ValueError("percentile requires values and a probability in [0, 1]")
    ordered = sorted(float(value) for value in values)
    position = probability * (len(ordered) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def paired_interaction(
    rows: Sequence[Mapping[str, Any]],
    *,
    width: int = 1200,
    metric: str = "purchase_recall_at_600",
    resamples: int = 10_000,
    bootstrap_seed: int = 16630,
) -> dict[str, Any]:
    """Compute the registered session-cluster paired difference-in-differences."""

    if width not in SEARCH_WIDTHS or metric not in {
        "purchase_recall_at_600",
        "first_prune_correct_purchase_path_survival",
    }:
        raise ValueError("unregistered interaction request")
    if resamples <= 0:
        raise ValueError("resamples must be positive")
    split = rows[0].get("split") if rows else None
    if not isinstance(split, str):
        raise ValueError("private rows must declare a split")
    admitted = validate_private_rows(rows, expected_split=split)
    indexed = {
        (
            row["analysis_unit_hash"],
            row["teacher"],
            row["aggregation"],
            row["search_width"],
            row["seed"],
        ): float(row[metric])
        for row in admitted
    }
    units = sorted({row["analysis_unit_hash"] for row in admitted})
    unit_effects: list[float] = []
    for unit in units:
        seed_effects = []
        for seed in SEEDS:
            context_effect = indexed[
                (unit, "esmm_session_context", "true_sum_mass", width, seed)
            ] - indexed[(unit, "esmm_session_context", "max_descendant", width, seed)]
            item_only_effect = indexed[
                (unit, "esmm_item_only", "true_sum_mass", width, seed)
            ] - indexed[(unit, "esmm_item_only", "max_descendant", width, seed)]
            interaction = context_effect - item_only_effect
            # Exact synthetic and tied empirical contrasts can accumulate a
            # sub-ULP residual through subtraction.  Canonicalize numerical
            # zero without introducing a scientific equivalence margin.
            if math.isclose(interaction, 0.0, rel_tol=0.0, abs_tol=1e-15):
                interaction = 0.0
            seed_effects.append(interaction)
        unit_effects.append(fmean(seed_effects))

    estimate = fmean(unit_effects)
    generator = random.Random(bootstrap_seed)
    samples = [
        fmean(unit_effects[generator.randrange(len(unit_effects))] for _ in unit_effects)
        for _ in range(resamples)
    ]
    lower = percentile(samples, 0.025)
    upper = percentile(samples, 0.975)
    non_positive = (sum(value <= 0.0 for value in samples) + 1.0) / (resamples + 1.0)
    non_negative = (sum(value >= 0.0 for value in samples) + 1.0) / (resamples + 1.0)
    raw_p = min(1.0, 2.0 * min(non_positive, non_negative))
    if lower > 0.0:
        decision = "positive_interaction"
    elif upper < 0.0:
        decision = "negative_interaction"
    else:
        decision = "null_or_inconclusive"
    return {
        "metric": metric,
        "width": width,
        "estimate": estimate,
        "confidence_interval_95": [lower, upper],
        "raw_p": raw_p,
        "decision": decision,
        "paired_session_clusters": len(unit_effects),
        "bootstrap_repetitions": resamples,
        "bootstrap_seed": bootstrap_seed,
    }


def _digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def make_synthetic_private_rows(
    *, interaction: float, units: int = 12, split: str = "train_fixture"
) -> list[dict[str, Any]]:
    """Create identifier-free synthetic rows for tests and the smoke path."""

    if units <= 0 or not math.isfinite(float(interaction)):
        raise ValueError("synthetic fixture requires finite interaction and positive units")
    rows: list[dict[str, Any]] = []
    for unit_index in range(units):
        unit = _digest(f"synthetic-unit-{unit_index}")
        unit_offset = (unit_index - units / 2.0) * 0.0002
        for teacher in TEACHERS:
            for aggregation in AGGREGATIONS:
                for width in SEARCH_WIDTHS:
                    for seed in SEEDS:
                        base = 0.30 + unit_offset + (seed - SEEDS[0]) * 0.00001
                        if teacher == "esmm_item_only" and aggregation == "true_sum_mass":
                            base += 0.01
                        elif teacher == "esmm_session_context" and aggregation == "max_descendant":
                            base += 0.02
                        elif teacher == "esmm_session_context" and aggregation == "true_sum_mass":
                            base += 0.03 + interaction
                        if width == 600:
                            base -= 0.015
                        rows.append(
                            {
                                "schema_version": "ptd_factorial_private_row_v1",
                                "split": split,
                                "analysis_unit_hash": unit,
                                "teacher": teacher,
                                "aggregation": aggregation,
                                "search_width": width,
                                "seed": seed,
                                "purchase_recall_at_600": base,
                                "first_prune_correct_purchase_path_survival": 0.90 + base * 0.05,
                                "paired_candidate_jaccard": 0.80 + width / 10000.0,
                                "candidate_set_sha256": _digest(
                                    f"candidate/{unit}/{teacher}/{aggregation}/{width}/{seed}"
                                ),
                                "teacher_checkpoint_sha256": _digest(
                                    f"teacher/{teacher}/{seed}"
                                ),
                                "student_checkpoint_sha256": _digest(
                                    f"student/{teacher}/{aggregation}/{seed}"
                                ),
                                "input_manifest_sha256": _digest("synthetic-input-manifest"),
                                "tree_sha256": _digest("synthetic-tree"),
                                "evaluation_code_sha256": _digest("synthetic-evaluator"),
                                "latency_ms": 1.0 + width / 10000.0,
                                "peak_accelerator_memory_bytes": 1024 + width,
                                "terminal_status": "complete",
                            }
                        )
    return rows


def run_train_only_smoke() -> dict[str, Any]:
    """Exercise teacher projection, scoring, matrix, rows, and aggregation in memory."""

    item_only_left = project_teacher_inputs(
        "esmm_item_only",
        item_features=(0.25, 0.75),
        strictly_earlier_history=("a", "b", "c", "d", "e"),
    )
    item_only_right = project_teacher_inputs(
        "esmm_item_only",
        item_features=(0.25, 0.75),
        strictly_earlier_history=("e", "d", "c", "b", "a", "z"),
    )
    if item_only_left != item_only_right:
        raise AssertionError("item-only projection leaked session history")
    contextual = project_teacher_inputs(
        "esmm_session_context",
        item_features=(0.25, 0.75),
        strictly_earlier_history=("a", "b", "c", "d", "e"),
    )
    if contextual == item_only_left:
        raise AssertionError("contextual projection did not retain history")
    joint = esmm_joint_probability(0.4, 0.25)
    calibrated = platt_calibrate_joint_probability(joint, slope=1.0, intercept=0.0)
    if not math.isclose(joint, calibrated, rel_tol=0.0, abs_tol=1e-12):
        raise AssertionError("identity Platt calibration changed the joint score")

    matrix = build_execution_matrix()
    rows = make_synthetic_private_rows(interaction=0.04, units=8)
    validate_private_rows(rows, expected_split="train_fixture")
    result = paired_interaction(rows, resamples=400)
    return {
        "fixture": "synthetic_train_only_no_real_outcome_access",
        "teacher_checkpoints": len(matrix["teacher_checkpoints"]),
        "student_fits": len(matrix["student_fits"]),
        "evaluation_cells": len(matrix["evaluation_cells"]),
        "private_rows": len(rows),
        "decision": result["decision"],
    }
