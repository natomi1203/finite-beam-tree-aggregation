#!/usr/bin/env python3
"""Verify the public YOOCHOOSE final-execution proof and optional protected archive."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def git_show(repository: Path, revision: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{revision}:{path}"],
        cwd=repository,
        check=True,
        capture_output=True,
    ).stdout


def verify_public(proof: dict[str, object]) -> None:
    summary_path = ROOT / "evidence" / "yoochoose_locked_test_summary_v1.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    bindings = proof["bound_artifacts"]
    if digest(summary_path) != bindings["public_summary_sha256"]:
        raise ValueError("public YOOCHOOSE summary digest mismatch")
    for name in (
        "trace_manifest_sha256",
        "trace_audit_sha256",
        "context_manifest_sha256",
        "checkpoint_manifest_sha256",
        "eligible_items_sha256",
        "locked_aggregate_sha256",
    ):
        if summary["bindings"][name] != bindings[name]:
            raise ValueError(f"public summary does not bind {name}")
    execution = proof["execution"]
    if summary["matrix"]["traces"] != execution["candidate_traces"]:
        raise ValueError("trace count mismatch")
    if summary["matrix"]["queries_per_trace"] != execution["queries_per_trace"]:
        raise ValueError("query count mismatch")
    if summary["labels"]["canonical_labels"] != execution["canonical_labels"]:
        raise ValueError("canonical-label count mismatch")
    if summary["labels"]["session_clusters"] != execution["session_clusters"]:
        raise ValueError("session-cluster count mismatch")


def verify_log(proof: dict[str, object], path: Path) -> None:
    expected = proof["archived_session_log"]
    if path.stat().st_size != expected["bytes"] or digest(path) != expected["sha256"]:
        raise ValueError("protected session-log identity mismatch")
    events = {event["line"]: event for event in proof["archived_events"]}
    found: set[int] = set()
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            if line_number not in events:
                continue
            event = events[line_number]
            if digest_bytes(raw) != event["raw_record_sha256"]:
                raise ValueError(f"archived event digest mismatch at line {line_number}")
            record = json.loads(raw)
            item = record.get("payload", {}).get("item", {})
            if record.get("ordinal") != event["ordinal"]:
                raise ValueError(f"archived event ordinal mismatch at line {line_number}")
            if record.get("timestamp") != event["timestamp_utc"]:
                raise ValueError(f"archived event timestamp mismatch at line {line_number}")
            if item.get("type") != "CommandExecution" or item.get("status") != "completed":
                raise ValueError(f"archived command was not completed at line {line_number}")
            output = str(item.get("aggregated_output", ""))
            if any(token not in output for token in event["required_output_tokens"]):
                raise ValueError(f"archived output token mismatch at line {line_number}")
            found.add(line_number)
    if found != set(events):
        raise ValueError("protected session log is missing required execution events")


def verify_repository(proof: dict[str, object], repository: Path) -> None:
    source = proof["source_history"]
    for revision in (
        source["candidate_recovery_commit"],
        source["candidate_runtime_optimization_commit"],
        source["locked_admission_code_commit"],
        source["public_summary_commit"],
    ):
        subprocess.run(
            ["git", "cat-file", "-e", f"{revision}^{{commit}}"],
            cwd=repository,
            check=True,
        )
    admission = git_show(
        repository,
        source["locked_admission_code_commit"],
        "research/ptd-controlled-factorial/scripts/admit_yoochoose_locked_test_labels.py",
    )
    if digest_bytes(admission) != source["locked_admission_code_sha256"]:
        raise ValueError("locked-admission code blob mismatch")
    summary = git_show(
        repository,
        source["public_summary_commit"],
        "research/ptd-controlled-factorial/evidence/yoochoose_locked_test_summary_v1.json",
    )
    if digest_bytes(summary) != proof["bound_artifacts"]["public_summary_sha256"]:
        raise ValueError("committed public-summary blob mismatch")
    metadata = subprocess.run(
        ["git", "show", "-s", "--format=%P%n%T", source["public_summary_commit"]],
        cwd=repository,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    if metadata != [source["public_summary_commit_parent"], source["public_summary_commit_tree"]]:
        raise ValueError("public-summary commit lineage mismatch")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--session-log", type=Path)
    parser.add_argument("--source-repository", type=Path)
    arguments = parser.parse_args()
    proof = json.loads(
        (ROOT / "evidence" / "yoochoose_final_execution_proof_v1.json").read_text(
            encoding="utf-8"
        )
    )
    verify_public(proof)
    levels = ["public"]
    if arguments.session_log is not None:
        verify_log(proof, arguments.session_log)
        levels.append("protected-log")
    if arguments.source_repository is not None:
        verify_repository(proof, arguments.source_repository)
        levels.append("source-git")
    print(
        "YOOCHOOSE final execution proof: PASS "
        f"(verified levels: {', '.join(levels)})"
    )


if __name__ == "__main__":
    main()
