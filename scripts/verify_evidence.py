#!/usr/bin/env python3
"""Verify the public aggregate evidence boundary for this paper release."""

from __future__ import annotations

import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = {
    "evidence/yoochoose_locked_test_summary_v1.json": "b36601123dc4ff2b436678aa09d7c399f4e075e8b6758b493a11e67933e270c9",
    "evidence/otto_final_evidence_v1.json": "35cbe4790428fe749d388dc0d05c4d598ac3b90eceaaa8e9db49be993d063e71",
    "evidence/diginetica_feasibility_gate_v1.json": "a11c9d89b209d629f159ecfa1f26a0305ab456e65432233a19c54bc438c8e5c5",
    "evidence/diginetica_locked_test_summary_v1.json": "a5fe95829156d269493a6d6ef41396f20168eada0b5aa341bd13d3e9d2a5dc9d",
    "evidence/synthetic_boundary_summary_v1.json": "89be482d0a49a580df992159f5ba440b1f0d836fb00b2531be27b3ed65edbd9a",
    "evidence/exploratory_mass_sweep_v1.json": "0beb398b16e2af18f14ef926d6b215ff6b13a921a08fed6f5618a2b74609f5d4",
}
REQUIRED_UNPOOLED_DESCRIPTORS = (
    "evidence/yoochoose_locked_test_summary_v1.json",
    "evidence/diginetica_source_preflight_v2.json",
)
FORBIDDEN = ("gs" + "://", "/" + "Users" + "/", "BEGIN " + "PRIVATE KEY", "github" + "_pat_")
TEXT_SUFFIXES = {".json", ".md", ".py", ".tex", ".bib", ".txt"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if len(ARTIFACTS) != 6:
        raise ValueError("expected exactly six claim-bearing evidence artifacts")
    for relative, expected in ARTIFACTS.items():
        path = ROOT / relative
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"invalid immutable evidence artifact: {relative}")
    for relative in REQUIRED_UNPOOLED_DESCRIPTORS:
        if not (ROOT / relative).is_file():
            raise ValueError(f"missing required aggregate descriptor: {relative}")
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        value = path.read_text(encoding="utf-8")
        if any(token in value for token in FORBIDDEN):
            raise ValueError(f"forbidden private marker in {path.relative_to(ROOT)}")
    print("finite-beam evidence release: PASS (7 aggregate artifacts; pooling prohibited)")


if __name__ == "__main__":
    main()
