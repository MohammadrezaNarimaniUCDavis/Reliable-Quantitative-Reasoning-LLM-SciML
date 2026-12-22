"""Validate typed quantitative task records against the schema and the release rules.

Usage:
    python framework/validate_task.py framework/examples/*.json
"""
import json
import sys
from pathlib import Path

import jsonschema

SCHEMA = json.loads((Path(__file__).parent / "task_specification.schema.json").read_text(encoding="utf-8"))


def release_rules(task):
    """Return a list of rule violations that the JSON Schema alone cannot express."""
    problems = []
    checks = task["acceptance_checks"]
    decision = task["release"]["decision"]
    if not any(c["independent"] for c in checks):
        problems.append("at least one acceptance check must be independent of the engine")
    if decision == "release":
        failed = [c["name"] for c in checks if c["outcome"] in ("fail", "not_run")]
        if failed:
            problems.append(f"released despite failed or unrun checks: {', '.join(failed)}")
    result = task.get("result", {})
    target_unit = task["specification"]["target"].get("unit")
    if result.get("unit") and target_unit and result["unit"] != target_unit:
        problems.append(f"result unit '{result['unit']}' differs from target unit '{target_unit}'")
    unc = result.get("uncertainty", {})
    if task["specification"]["operation"] == "forecast" and unc.get("representation", "none") == "none":
        problems.append("forecasts must report an uncertainty representation")
    if unc.get("representation") not in (None, "none") and not any(
            c["kind"] in ("calibration", "coverage", "proper_score") for c in checks):
        problems.append("reported uncertainty requires a calibration, coverage, or proper-score check")
    return problems


def validate(path):
    task = json.loads(Path(path).read_text(encoding="utf-8"))
    errors = [f"schema: {e.message} at /{'/'.join(map(str, e.path))}"
              for e in jsonschema.Draft202012Validator(SCHEMA).iter_errors(task)]
    if not errors:
        errors = release_rules(task)
    return task.get("task_id", path), errors


def main(paths):
    status = 0
    for p in paths:
        tid, errors = validate(p)
        if errors:
            status = 1
            print(f"FAIL  {tid}")
            for e in errors:
                print(f"      - {e}")
        else:
            print(f"OK    {tid}")
    return status


if __name__ == "__main__":
    targets = sys.argv[1:] or sorted(str(p) for p in (Path(__file__).parent / "examples").glob("*.json"))
    sys.exit(main(targets))
