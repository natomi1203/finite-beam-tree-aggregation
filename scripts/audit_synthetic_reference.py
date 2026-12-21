#!/usr/bin/env python3
"""Audit the reproduced historical map and its aggregation-paired correction."""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reference import boundary  # noqa: E402
from scripts.run_synthetic_boundary_paired import stable_target as paired_target  # noqa: E402


FACTOR_NAMES = (
    "teacher_context",
    "branching_factor",
    "purchase_signal_density",
    "descendant_mass_concentration",
    "beam_width",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def direction(value: float) -> str:
    return "positive" if value > 0.0 else "negative" if value < 0.0 else "zero"


def historical_target(cell: dict[str, object], query: int) -> int:
    encoded = json.dumps([cell, query], sort_keys=True).encode("utf-8")
    return int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big") % boundary.CATALOG_SIZE


def summarize(payload: dict[str, object]) -> dict[str, object]:
    pairs: dict[tuple[tuple[object, ...], int], dict[str, dict[str, object]]] = defaultdict(dict)
    for result in payload["cells"]:
        factors = tuple(result[name] for name in FACTOR_NAMES)
        pairs[(factors, int(result["seed"]))][str(result["aggregation"])] = result

    counts: dict[str, dict[str, int]] = {}
    directions: dict[tuple[object, ...], dict[str, str]] = defaultdict(dict)
    factor_keys = sorted({key for key, _seed in pairs})
    for metric in ("purchase_recall_at_600", "first_prune_path_survival"):
        observed: Counter[str] = Counter()
        for factors in factor_keys:
            deltas = [
                float(pairs[(factors, seed)]["true_sum_mass"][metric])
                - float(pairs[(factors, seed)]["max_descendant"][metric])
                for seed in boundary.SEEDS
            ]
            value = direction(sum(deltas) / len(deltas))
            observed[value] += 1
            directions[factors][metric] = value
        counts[metric] = {
            name: observed[name] for name in ("positive", "negative", "zero")
        }

    eligible = [
        value
        for value in directions.values()
        if value["purchase_recall_at_600"] != "zero"
        and value["first_prune_path_survival"] != "zero"
    ]
    same_direction = sum(
        value["purchase_recall_at_600"] == value["first_prune_path_survival"]
        for value in eligible
    )
    singleton_pairs = [
        arms
        for (factors, _seed), arms in pairs.items()
        if factors[1] == 32 and factors[4] == 1200
    ]
    identical = sum(
        arms["true_sum_mass"]["purchase_recall_at_600"]
        == arms["max_descendant"]["purchase_recall_at_600"]
        and arms["true_sum_mass"]["first_prune_path_survival"]
        == arms["max_descendant"]["first_prune_path_survival"]
        for arms in singleton_pairs
    )
    return {
        "registered_cells": len(payload["cells"]),
        "queries_per_cell": payload["queries_per_cell"],
        "purchase_recall_at_600_direction_counts": counts["purchase_recall_at_600"],
        "first_prune_path_survival_direction_counts": counts["first_prune_path_survival"],
        "nonzero_same_direction_recall_and_survival": {
            "same_direction": same_direction,
            "eligible_comparisons": len(eligible),
        },
        "branching_32_width_1200_identical_seed_pairs": {
            "identical": identical,
            "total": len(singleton_pairs),
        },
    }


def main() -> None:
    historical_path = ROOT / "evidence" / "synthetic_boundary_v1_reproduced.json"
    corrected_path = ROOT / "evidence" / "synthetic_boundary_paired_v2.json"
    record = json.loads(
        (ROOT / "evidence" / "synthetic_reference_reconciliation_v2.json").read_text(
            encoding="utf-8"
        )
    )
    historical = json.loads(historical_path.read_text(encoding="utf-8"))
    corrected = json.loads(corrected_path.read_text(encoding="utf-8"))

    if digest(historical_path) != record["historical"]["reproduced_source_result_sha256"]:
        raise ValueError("historical source result digest mismatch")
    if digest(corrected_path) != record["corrected"]["source_result_sha256"]:
        raise ValueError("corrected source result digest mismatch")
    if digest(ROOT / "scripts" / "run_synthetic_boundary_historical_v1.py") != record["historical"]["runner_sha256"]:
        raise ValueError("historical runner digest mismatch")
    if digest(ROOT / "scripts" / "run_synthetic_boundary_paired.py") != record["corrected"]["runner_sha256"]:
        raise ValueError("corrected runner digest mismatch")

    historical_summary = summarize(historical)
    corrected_summary = summarize(corrected)
    for metric in ("purchase_recall_at_600", "first_prune_path_survival"):
        if historical_summary[f"{metric}_direction_counts"] != record["historical"][f"{metric}_direction_counts"]:
            raise ValueError(f"historical {metric} counts mismatch")
        if corrected_summary[f"{metric}_direction_counts"] != record["corrected"][f"{metric}_direction_counts"]:
            raise ValueError(f"corrected {metric} counts mismatch")
    for name in (
        "nonzero_same_direction_recall_and_survival",
        "branching_32_width_1200_identical_seed_pairs",
    ):
        if corrected_summary[name] != record["corrected"][name]:
            raise ValueError(f"corrected {name} mismatch")

    cells: dict[tuple[object, ...], dict[str, dict[str, object]]] = defaultdict(dict)
    for cell in boundary.synthetic_cells():
        key = tuple(cell[name] for name in (*FACTOR_NAMES, "seed"))
        cells[key][str(cell["aggregation"])] = cell
    same_historical = 0
    same_corrected = 0
    total = 0
    for arms in cells.values():
        for query in range(int(historical["queries_per_cell"])):
            old_targets = [historical_target(arms[name], query) for name in boundary.AGGREGATIONS]
            new_targets = [paired_target(arms[name], query) for name in boundary.AGGREGATIONS]
            same_historical += old_targets[0] == old_targets[1]
            same_corrected += new_targets[0] == new_targets[1]
            total += 1
    expected_pairing = record["pairing_audit"]
    if (
        total != expected_pairing["aggregation_pairs_times_queries"]
        or same_historical != expected_pairing["same_target_by_hash_collision"]
        or total - same_historical != expected_pairing["different_target"]
        or same_corrected != total
    ):
        raise ValueError("target-pairing audit mismatch")

    print(
        json.dumps(
            {
                "historical_sha256_reproduced": True,
                "historical_same_target_pairs": same_historical,
                "historical_total_pairs": total,
                "corrected_all_targets_paired": True,
                "corrected_summary": corrected_summary,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
