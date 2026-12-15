"""Deterministic public contracts for the finite-beam boundary study.

The synthetic utilities deliberately model only the candidate-generation
mechanism. They are not a substitute for the separately preregistered public
data confirmation and do not consume behavioral records.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import math
import random
from typing import Iterable, Sequence


DATASETS = ("RetailRocket", "YOOCHOOSE")
TEACHER_CONTEXTS = ("item_only", "strictly_earlier_session_context")
AGGREGATIONS = ("max_descendant", "true_sum_mass")
BRANCHING_FACTORS = (8, 32)
PURCHASE_SIGNAL_DENSITIES = (0.02, 0.1)
MASS_CONCENTRATIONS = ("concentrated", "diffuse")
BEAM_WIDTHS = (600, 1200)
SEEDS = (16630, 16631, 16632)
CATALOG_SIZE = 32768


@dataclass(frozen=True)
class SyntheticCell:
    teacher_context: str
    branching_factor: int
    purchase_signal_density: float
    descendant_mass_concentration: str
    aggregation: str
    beam_width: int
    seed: int


@dataclass(frozen=True)
class PublicCell:
    dataset: str
    teacher_context: str
    branching_factor: int
    aggregation: str
    beam_width: int
    seed: int


def synthetic_cells() -> list[dict[str, object]]:
    """Return the preregistered 192-cell synthetic boundary map."""
    return [
        asdict(
            SyntheticCell(
                teacher_context=teacher,
                branching_factor=branching,
                purchase_signal_density=density,
                descendant_mass_concentration=concentration,
                aggregation=aggregation,
                beam_width=width,
                seed=seed,
            )
        )
        for teacher in TEACHER_CONTEXTS
        for branching in BRANCHING_FACTORS
        for density in PURCHASE_SIGNAL_DENSITIES
        for concentration in MASS_CONCENTRATIONS
        for aggregation in AGGREGATIONS
        for width in BEAM_WIDTHS
        for seed in SEEDS
    ]


def public_cells() -> list[dict[str, object]]:
    """Return the 96 fixed candidate-stage evaluation cells.

    Teacher fitting is intentionally separate: each dataset/teacher/seed fit is
    frozen before tree, aggregation, or width comparisons are evaluated.
    """
    return [
        asdict(
            PublicCell(
                dataset=dataset,
                teacher_context=teacher,
                branching_factor=branching,
                aggregation=aggregation,
                beam_width=width,
                seed=seed,
            )
        )
        for dataset in DATASETS
        for teacher in TEACHER_CONTEXTS
        for branching in BRANCHING_FACTORS
        for aggregation in AGGREGATIONS
        for width in BEAM_WIDTHS
        for seed in SEEDS
    ]


def aggregation_score(values: Sequence[float], aggregation: str) -> float:
    """Aggregate nonnegative descendant scores by the registered rule."""
    if aggregation not in AGGREGATIONS:
        raise ValueError("unknown aggregation")
    if not values or any(not math.isfinite(value) or value < 0.0 for value in values):
        raise ValueError("scores must be nonempty, finite, and nonnegative")
    return max(values) if aggregation == "max_descendant" else sum(values)


def _stable_seed(*parts: object) -> int:
    encoded = "|".join(map(str, parts)).encode("utf-8")
    return int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big")


def synthetic_leaf_scores(
    *,
    catalog_size: int,
    target_item: int,
    teacher_context: str,
    purchase_signal_density: float,
    descendant_mass_concentration: str,
    seed: int,
) -> list[float]:
    """Generate deterministic nonnegative leaf scores for mechanism tests.

    Session context increases the target score only in this synthetic model; it
    is an explicit intervention, not an empirical estimate.
    """
    if catalog_size <= 1 or target_item not in range(catalog_size):
        raise ValueError("target_item must index a catalog with at least two items")
    if teacher_context not in TEACHER_CONTEXTS:
        raise ValueError("unknown teacher context")
    if purchase_signal_density not in PURCHASE_SIGNAL_DENSITIES:
        raise ValueError("unregistered purchase signal density")
    if descendant_mass_concentration not in MASS_CONCENTRATIONS:
        raise ValueError("unknown mass concentration")
    rng = random.Random(
        _stable_seed(
            catalog_size,
            target_item,
            teacher_context,
            purchase_signal_density,
            descendant_mass_concentration,
            seed,
        )
    )
    exponent = 8.0 if descendant_mass_concentration == "concentrated" else 1.0
    scores = [rng.random() ** exponent + 1e-12 for _ in range(catalog_size)]
    target_boost = purchase_signal_density
    if teacher_context == "strictly_earlier_session_context":
        target_boost *= 2.0
    scores[target_item] += target_boost
    return scores


def beam_retrieve(
    leaf_scores: Sequence[float],
    *,
    target_item: int,
    branching_factor: int,
    beam_width: int,
    aggregation: str,
    return_k: int = 600,
) -> dict[str, object]:
    """Run complete-tree beam traversal and return target survival diagnostics."""
    size = len(leaf_scores)
    if size <= 1 or size % branching_factor:
        raise ValueError("leaf count must be divisible by the branching factor")
    if branching_factor not in BRANCHING_FACTORS or beam_width not in BEAM_WIDTHS:
        raise ValueError("unregistered branching factor or beam width")
    if target_item not in range(size) or not 0 < return_k <= size:
        raise ValueError("invalid target item or return_k")
    depth = 0
    leaves_per_node = size
    while leaves_per_node > 1:
        if leaves_per_node % branching_factor:
            raise ValueError("leaf count must be an exact power of branching factor")
        leaves_per_node //= branching_factor
        depth += 1

    nodes = [(0, size)]
    first_prune_survival: bool | None = None
    for _ in range(depth):
        children: list[tuple[float, int, int]] = []
        for start, end in nodes:
            span = (end - start) // branching_factor
            for child_start in range(start, end, span):
                child_end = child_start + span
                children.append(
                    (aggregation_score(leaf_scores[child_start:child_end], aggregation), child_start, child_end)
                )
        children.sort(key=lambda row: (-row[0], row[1]))
        retained = children[: min(beam_width, len(children))]
        if first_prune_survival is None and len(children) > beam_width:
            first_prune_survival = any(start <= target_item < end for _, start, end in retained)
        nodes = [(start, end) for _, start, end in retained]

    candidate_items = sorted({start for start, _ in nodes}, key=lambda item: (-leaf_scores[item], item))[:return_k]
    return {
        "candidate_items": candidate_items,
        "target_returned": target_item in candidate_items,
        "first_prune_target_path_survived": first_prune_survival,
    }


def synthetic_smoke_result(seed: int = 16630) -> dict[str, object]:
    """Produce a deterministic, small non-evidence simulation fixture."""
    target = 97
    scores = synthetic_leaf_scores(
        catalog_size=CATALOG_SIZE,
        target_item=target,
        teacher_context="strictly_earlier_session_context",
        purchase_signal_density=0.1,
        descendant_mass_concentration="diffuse",
        seed=seed,
    )
    return {
        aggregation: beam_retrieve(
            scores,
            target_item=target,
            branching_factor=32,
            beam_width=600,
            aggregation=aggregation,
        )
        for aggregation in AGGREGATIONS
    }
