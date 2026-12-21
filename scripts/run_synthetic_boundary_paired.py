#!/usr/bin/env python3
"""Run the synthetic boundary map with aggregation-matched queries.

The historical v1 runner hashed the complete cell, including ``aggregation``,
when selecting a target item.  Its Sum and Max arms therefore evaluated
different targets and different score vectors.  This corrected runner hashes
only pre-aggregation factors and evaluates both aggregation rules on the same
target and leaf scores for every query.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reference.boundary import (  # noqa: E402
    AGGREGATIONS,
    CATALOG_SIZE,
    beam_retrieve,
    synthetic_cells,
    synthetic_leaf_scores,
)


def comparison_key(cell: dict[str, object]) -> dict[str, object]:
    """Return factors that must be shared across aggregation arms."""
    return {name: value for name, value in cell.items() if name != "aggregation"}


def stable_target(cell: dict[str, object], query: int) -> int:
    encoded = json.dumps([comparison_key(cell), query], sort_keys=True).encode("utf-8")
    return int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big") % CATALOG_SIZE


def run_pair(cell: dict[str, object], queries: int) -> list[dict[str, object]]:
    totals = {
        aggregation: {"returned": 0, "survived": 0, "first_prune_observed": 0}
        for aggregation in AGGREGATIONS
    }
    for query in range(queries):
        target = stable_target(cell, query)
        scores = synthetic_leaf_scores(
            catalog_size=CATALOG_SIZE,
            target_item=target,
            teacher_context=str(cell["teacher_context"]),
            purchase_signal_density=float(cell["purchase_signal_density"]),
            descendant_mass_concentration=str(cell["descendant_mass_concentration"]),
            seed=int(cell["seed"]),
        )
        for aggregation in AGGREGATIONS:
            result = beam_retrieve(
                scores,
                target_item=target,
                branching_factor=int(cell["branching_factor"]),
                beam_width=int(cell["beam_width"]),
                aggregation=aggregation,
            )
            totals[aggregation]["returned"] += int(bool(result["target_returned"]))
            if result["first_prune_target_path_survived"] is not None:
                totals[aggregation]["first_prune_observed"] += 1
                totals[aggregation]["survived"] += int(
                    bool(result["first_prune_target_path_survived"])
                )

    results = []
    for aggregation in AGGREGATIONS:
        values = totals[aggregation]
        observed = values["first_prune_observed"]
        results.append(
            {
                **comparison_key(cell),
                "aggregation": aggregation,
                "queries": queries,
                "purchase_recall_at_600": values["returned"] / queries,
                "first_prune_path_survival": (
                    values["survived"] / observed if observed else None
                ),
            }
        )
    return results


def run_pair_task(task: tuple[dict[str, object], int]) -> list[dict[str, object]]:
    """Pickle-friendly wrapper used only for deterministic process parallelism."""
    return run_pair(*task)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries-per-cell", type=int, required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.queries_per_cell < 1:
        raise ValueError("queries-per-cell must be positive")
    if arguments.workers < 1:
        raise ValueError("workers must be positive")
    if arguments.output.exists():
        raise FileExistsError(f"refusing to overwrite {arguments.output}")

    representatives: dict[str, dict[str, object]] = {}
    for cell in synthetic_cells():
        key = json.dumps(comparison_key(cell), sort_keys=True)
        representatives.setdefault(key, cell)
    tasks = [
        (representatives[key], arguments.queries_per_cell)
        for key in sorted(representatives)
    ]
    if arguments.workers == 1:
        pair_results = map(run_pair_task, tasks)
    else:
        executor = ProcessPoolExecutor(max_workers=arguments.workers)
        pair_results = executor.map(run_pair_task, tasks)
    try:
        results = [result for pair in pair_results for result in pair]
    finally:
        if arguments.workers != 1:
            executor.shutdown()
    payload = {
        "schema_version": "ptd_synthetic_boundary_paired_v2",
        "evidence_state": "synthetic_only_not_public_data_confirmation",
        "supersedes_for_inference": "ptd_synthetic_boundary_v1",
        "correction": "target and leaf scores are shared across aggregation arms",
        "catalog_size": CATALOG_SIZE,
        "queries_per_cell": arguments.queries_per_cell,
        "registered_cells": len(results),
        "cells": results,
    }
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(results)} aggregate synthetic cells to {arguments.output}")


if __name__ == "__main__":
    main()
