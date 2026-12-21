#!/usr/bin/env python3
"""Run the registered synthetic boundary map and emit aggregate-only JSON."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reference.boundary import (  # noqa: E402
    CATALOG_SIZE,
    beam_retrieve,
    synthetic_cells,
    synthetic_leaf_scores,
)


def stable_target(cell: dict[str, object], query: int) -> int:
    encoded = json.dumps([cell, query], sort_keys=True).encode("utf-8")
    return int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big") % CATALOG_SIZE


def run_cell(cell: dict[str, object], queries: int) -> dict[str, object]:
    returned = 0
    survived = 0
    first_prune_observed = 0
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
        result = beam_retrieve(
            scores,
            target_item=target,
            branching_factor=int(cell["branching_factor"]),
            beam_width=int(cell["beam_width"]),
            aggregation=str(cell["aggregation"]),
        )
        returned += int(bool(result["target_returned"]))
        if result["first_prune_target_path_survived"] is not None:
            first_prune_observed += 1
            survived += int(bool(result["first_prune_target_path_survived"]))
    return {
        **cell,
        "queries": queries,
        "purchase_recall_at_600": returned / queries,
        "first_prune_path_survival": survived / first_prune_observed,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries-per-cell", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    if arguments.queries_per_cell < 1:
        raise ValueError("queries-per-cell must be positive")
    if arguments.output.exists():
        raise FileExistsError(f"refusing to overwrite {arguments.output}")
    results = [run_cell(cell, arguments.queries_per_cell) for cell in synthetic_cells()]
    payload = {
        "schema_version": "ptd_synthetic_boundary_v1",
        "evidence_state": "synthetic_only_not_public_data_confirmation",
        "catalog_size": CATALOG_SIZE,
        "queries_per_cell": arguments.queries_per_cell,
        "registered_cells": len(results),
        "cells": results,
    }
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {len(results)} aggregate synthetic cells to {arguments.output}")


if __name__ == "__main__":
    main()
