#!/usr/bin/env python3
"""Verify the public aggregate evidence boundary for this paper release."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = {
    "evidence/yoochoose_controlled_validation_summary_v2.json": "5011c281cd59c61a70245fdb1adea4a585021a369a00fdcd859cad06381eab29",
    "evidence/yoochoose_locked_test_summary_v1.json": "b36601123dc4ff2b436678aa09d7c399f4e075e8b6758b493a11e67933e270c9",
    "evidence/yoochoose_final_execution_proof_v1.json": "249ad6b3e2bece3b587c112bb8e5a6fc88b90c448f8fbd283a62b7fe79375a11",
    "evidence/yoochoose_runtime_binding_pending_review_v1.json": "4b8cc17614291dd0b2ee1de331c6e0679eb2289e726c3e99e6f9c69d36363693",
    "evidence/diginetica_source_preflight_v2.json": "c68bcf3a0587533ca93f290844c9a3b71e7ab4d16b54422b5306eddfc6ca5672",
    "evidence/diginetica_feasibility_gate_v1.json": "a11c9d89b209d629f159ecfa1f26a0305ab456e65432233a19c54bc438c8e5c5",
    "evidence/diginetica_locked_test_summary_v1.json": "a5fe95829156d269493a6d6ef41396f20168eada0b5aa341bd13d3e9d2a5dc9d",
    "evidence/diginetica_count_flow_v1.json": "d7293e4261f37b72c6568776c231e3240f4720b9af94cd2d5fcee847a5bfc657",
    "evidence/otto_final_evidence_v1.json": "35cbe4790428fe749d388dc0d05c4d598ac3b90eceaaa8e9db49be993d063e71",
    "evidence/otto_runtime_binding_validation_v2.json": "b6b42c5c3901c8c6215efa5810fea6d82bce93cea4ed956330cfb71dbb319b68",
    "evidence/otto_runtime_binding_locked_test_v1.json": "9684b6fd34cc0523ed08f8b613c4957f6593ad46a7de59e6b75f614a25988865",
    "evidence/otto_registration_timeline_v1.json": "8bbe59a5c981cf836e59af0c5a60aec610f61484d04e54fd70c75d5e76dcd50b",
    "evidence/synthetic_boundary_summary_v1.json": "89be482d0a49a580df992159f5ba440b1f0d836fb00b2531be27b3ed65edbd9a",
    "evidence/synthetic_boundary_v1_reproduced.json": "521348b42ff17237f739f0de08b128d17fea4af9b382c5270f1060cf23308509",
    "evidence/synthetic_boundary_paired_v2.json": "9521bf35ace0ba38435940706c825413e7f604c078c79082584b16c26ee0df60",
    "evidence/synthetic_reference_reconciliation_v2.json": "514e54491f99cf653abc26fc3f37de911d4b3f941c56a84d9bdf7105ffd34fa3",
    "evidence/exploratory_mass_sweep_v1.json": "0beb398b16e2af18f14ef926d6b215ff6b13a921a08fed6f5618a2b74609f5d4",
    "evidence/review_gate_status_v1.json": "d254a1121e450e6f9b6cee08a41b02ac325c51c8501469828a153b704a6bfc5c",
    "evidence/runtime_lineage_manifest_v1.json": "4127ece9a19dbad8ae753c5375c7f9b4ec8276d8946bac6783ca9b3fc07e9932",
    "evidence/integrated_evidence_ledger_v2.json": "838ed0b6f0d557bfe4f289cbbe42cffc540bcd805ff7f29964ec4f9f3ca48067",
    "protocols/boundary_protocol.json": "d806dbc17c144fa08bcd980826237c7c8495588a15a78dfb46013612dd4ff959",
    "protocols/diginetica_full_execution_protocol_v3.json": "719dc7e7b27b9fee24dd4e1ba87baed34b37dcf5ffd7bffc4cf9135ddf98eddf",
    "protocols/otto_reachability_protocol_frozen_validation_v1.json": "3d0a3f6615b492e731650686b394d330ee6cd120fa4dd1f813c028808a85bc98",
    "protocols/otto_execution_contract_v1.md": "d53f014faff418ebe5bceb99ba2092d2bea651b857a4e5a5dbec80bbac3eeff6",
    "protocols/student_target_edge_cases_v1.json": "8875a7b29f9d5f8f1b0e9b4556306bd93b7a5cf43db3858bda7403504568f38b",
}
FORBIDDEN = ("gs" + "://", "/" + "Users" + "/", "BEGIN " + "PRIVATE KEY", "github" + "_pat_")
TEXT_SUFFIXES = {".json", ".md", ".py", ".tex", ".bib", ".txt"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    for relative, expected in ARTIFACTS.items():
        path = ROOT / relative
        if not path.is_file() or digest(path) != expected:
            raise ValueError(f"invalid immutable evidence artifact: {relative}")

    ledger = json.loads((ROOT / "evidence/integrated_evidence_ledger_v2.json").read_text())
    if ledger["pooling_policy"] != "No estimates are statistically pooled across datasets or studies.":
        raise ValueError("integrated ledger pooling policy changed")
    for record in ledger["records"]:
        path = ROOT / "evidence" / record["artifact"]
        if not path.is_file() or digest(path) != record["sha256"]:
            raise ValueError(f"integrated ledger binding failed: {record['artifact']}")

    review = json.loads((ROOT / "evidence/review_gate_status_v1.json").read_text())
    if any(
        study.get("independent_review_completed") is True
        for study in review["studies"].values()
    ):
        raise ValueError("release unexpectedly asserts independent review")

    final_proof = json.loads(
        (ROOT / "evidence/yoochoose_final_execution_proof_v1.json").read_text()
    )
    if (
        final_proof["verification"]["live_protected_artifact_rehash_available"] is not False
        or final_proof["verification"]["independent_review_completed"] is not False
    ):
        raise ValueError("YOOCHOOSE final proof overstates its verification boundary")

    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        value = path.read_text(encoding="utf-8")
        if any(token in value for token in FORBIDDEN):
            raise ValueError(f"forbidden private marker in {path.relative_to(ROOT)}")

    print(
        "finite-beam evidence release: PASS "
        f"({len(ARTIFACTS)} hash-bound records; ledger and review gates verified)"
    )


if __name__ == "__main__":
    main()
