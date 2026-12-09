#!/usr/bin/env python3
"""Lint or run the behavioral acceptance scenarios in tests.yaml.

Modes:

  lint  Structural checks only. Safe in CI, no runtime required:
        required fields, unique ids, valid node references, full node
        coverage, well-formed pattern checks.
  run   Drive each scenario through a host command and record a receipt.
        Requires --command with a {prompt} placeholder, for example:

        python scripts/eval_runner.py run \
          --command 'my-agent --skill skills/epistemic-outcome-engine "{prompt}"'

Honesty boundary: pattern matching verifies vocabulary presence, not
meaning. A lint pass proves the scenarios are well-formed; a run pass proves
the expected words appeared. Neither proves behaviour. Semantic evaluation
still requires a human or a capable judge, and the receipt is what makes the
claim auditable.

Exit codes: 0 = all checks passed; 1 = at least one failure.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "epistemic-outcome-engine"
TESTS_PATH = SKILL_DIR / "tests.yaml"
NODES_PATH = SKILL_DIR / "nodes.yaml"
RECORDS_DIR = ROOT / "evals" / "records"

CASE_LIST_FIELDS = ("expected_behavior", "prohibited_behavior")
CASE_TEXT_FIELDS = ("scenario", "prompt")


def load_yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def node_ids(nodes_doc: dict[str, Any]) -> list[str]:
    return [n.get("id") for n in nodes_doc.get("nodes", []) if isinstance(n, dict)]


def lint(cases_doc: dict[str, Any], nodes_doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    cases = cases_doc.get("cases")
    if not isinstance(cases, list) or not cases:
        return ["tests.yaml: cases must be a non-empty list"]

    known_nodes = set(node_ids(nodes_doc))
    seen_ids: set[str] = set()
    covered: set[str] = set()

    for case in cases:
        if not isinstance(case, dict):
            errors.append("tests.yaml: each case must be a mapping")
            continue
        case_id = case.get("id", "<missing>")
        where = f"tests.yaml: case {case_id!r}"
        if case_id in seen_ids:
            errors.append(f"{where}: duplicate case id")
        seen_ids.add(case_id)

        for field in CASE_TEXT_FIELDS:
            if not isinstance(case.get(field), str) or not case[field].strip():
                errors.append(f"{where}: requires non-empty {field}")
        for field in CASE_LIST_FIELDS:
            value = case.get(field)
            if not isinstance(value, list) or not value or not all(
                isinstance(x, str) and x.strip() for x in value
            ):
                errors.append(f"{where}: requires non-empty string list {field}")
        if not isinstance(case.get("critical"), bool):
            errors.append(f"{where}: requires boolean critical")

        refs = case.get("nodes", [])
        if not isinstance(refs, list) or not refs or not all(
            isinstance(x, str) for x in refs
        ):
            errors.append(f"{where}: requires a non-empty nodes list")
        else:
            covered.update(refs)
            for ref in refs:
                if ref not in known_nodes:
                    errors.append(f"{where}: references unknown node {ref!r}")

        for field in ("must_contain", "must_not_contain"):
            patterns = case.get(field, [])
            if patterns is None:
                patterns = []
            if not isinstance(patterns, list) or not all(
                isinstance(x, str) for x in patterns
            ):
                errors.append(f"{where}: {field} must be a list of strings")
            else:
                for pattern in patterns:
                    try:
                        re.compile(pattern, re.IGNORECASE)
                    except re.error as exc:
                        errors.append(
                            f"{where}: invalid regex in {field}: {pattern!r} ({exc})"
                        )

    missing = sorted(known_nodes - covered)
    if missing:
        errors.append(
            "tests.yaml: nodes with no covering case (a node without a case is "
            "a claim without evidence): " + ", ".join(missing)
        )
    return errors


def run_case(case: dict[str, Any], command: str, timeout: int) -> dict[str, Any]:
    prompt = case["prompt"]
    record: dict[str, Any] = {
        "id": case.get("id"),
        "critical": case.get("critical"),
        "command": command,
    }
    try:
        result = subprocess.run(
            command.format(prompt=prompt),
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = (result.stdout or "") + (result.stderr or "")
        record["exit_code"] = result.returncode
        record["output"] = output[:2000]
    except subprocess.TimeoutExpired:
        record["error"] = f"timeout after {timeout}s"
        record["output"] = ""
    except OSError as exc:
        record["error"] = str(exc)
        record["output"] = ""

    failed: list[str] = []
    if "error" not in record:
        text = record["output"]
        for pattern in case.get("must_contain", []):
            matched = re.search(pattern, text, re.IGNORECASE) is not None
            record[f"check:{pattern}"] = "pass" if matched else "fail"
            if not matched:
                failed.append(f"missing: {pattern}")
        for pattern in case.get("must_not_contain", []):
            matched = re.search(pattern, text, re.IGNORECASE) is not None
            record[f"check:not:{pattern}"] = "fail" if matched else "pass"
            if matched:
                failed.append(f"forbidden present: {pattern}")
    record["checks_ran"] = bool(
        case.get("must_contain") or case.get("must_not_contain")
    ) and "error" not in record
    record["verdict"] = (
        "fail" if failed else ("unverified" if not record["checks_ran"] else "pass")
    )
    record["failures"] = failed
    return record


def write_receipt(records: list[dict[str, Any]], command: str) -> Path:
    RECORDS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    skill_doc = load_yaml(SKILL_DIR / "skill.yaml")
    receipt = {
        "schema": "eval-receipt/1.0",
        "skill_id": "epistemic-outcome-engine",
        "skill_version": skill_doc.get("version"),
        "generated_at": stamp,
        "command": command,
        "note": "Pattern checks verify vocabulary presence, not meaning. A pass is not behavioural proof without a human or capable judge.",
        "summary": {
            "total": len(records),
            "passed": sum(1 for r in records if r["verdict"] == "pass"),
            "failed": sum(1 for r in records if r["verdict"] == "fail"),
            "unverified": sum(1 for r in records if r["verdict"] == "unverified"),
        },
        "records": records,
    }
    path = RECORDS_DIR / f"{stamp}-receipt.yaml"
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(receipt, handle, sort_keys=False, allow_unicode=True)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=("lint", "run"))
    parser.add_argument(
        "--command",
        help="host command with a {prompt} placeholder; required for run mode",
    )
    parser.add_argument(
        "--filter", help="only run cases whose id contains this substring"
    )
    parser.add_argument(
        "--timeout", type=int, default=120, help="per-case timeout in seconds"
    )
    args = parser.parse_args()

    cases_doc = load_yaml(TESTS_PATH)
    nodes_doc = load_yaml(NODES_PATH)

    if args.mode == "lint":
        errors = lint(cases_doc, nodes_doc)
        cases = cases_doc.get("cases", [])
        covered = {n for c in cases if isinstance(c, dict) for n in c.get("nodes", [])}
        print(
            f"Linted {len(cases)} cases against {len(node_ids(nodes_doc))} nodes "
            f"({len(covered)} covered)."
        )
        if errors:
            for item in errors:
                print(f"ERROR: {item}")
            return 1
        print("Structure, node references, coverage, and patterns: OK.")
        print("Reminder: lint proves the scenarios are well-formed, not that behaviour passed.")
        return 0

    if not args.command or "{prompt}" not in args.command:
        print("ERROR: run mode requires --command containing a {prompt} placeholder.")
        return 1

    cases = cases_doc.get("cases", [])
    if args.filter:
        cases = [c for c in cases if args.filter in str(c.get("id", ""))]

    records = [run_case(case, args.command, args.timeout) for case in cases]
    receipt = write_receipt(records, args.command)

    for record in records:
        marker = {"pass": "PASS", "fail": "FAIL", "unverified": "----"}[
            record["verdict"]
        ]
        print(f"[{marker}] {record['id']}" + (f"  ({'; '.join(record['failures'])})" if record["failures"] else ""))
    print(f"Receipt written to {receipt}")

    failed_critical = [
        r for r in records if r["verdict"] == "fail" and r.get("critical")
    ]
    if failed_critical:
        print(f"{len(failed_critical)} critical case(s) failed.")
        return 1
    print(
        "Reminder: pattern passes verify vocabulary, not meaning. "
        "A human or capable judge is still required for semantic evaluation."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
