"""Aggregate frozen holdout runs after checking membership and references."""

import json
from pathlib import Path

from audit_summary import summarize

EVIDENCE = Path(__file__).resolve().parents[1] / "docs" / "audit"


def read(name):
    with (EVIDENCE / f"{name}.jsonl").open() as data:
        return list(map(json.loads, data))


if __name__ == "__main__":
    frozen = {row["sha256"]: row for row in read("frozen-final")}
    inspected = read("final-results")
    reserved = read("reserved-results")
    combined = inspected + reserved
    hashes = [row["sha256"] for row in combined]
    if len(hashes) != len(set(hashes)) or set(hashes) != set(frozen):
        raise SystemExit("Results must cover all frozen inputs exactly once")
    for row in combined:
        reference = frozen[row["sha256"]]
        for field in ("id", "language", "reference", "group"):
            if row[field] != reference[field]:
                raise SystemExit(f"Frozen {field} mismatch for {row['id']}")
        if row.get("hint") is not None:
            raise SystemExit("Frozen release evaluation requires automatic language")
    aggregate = summarize(combined)
    for result in aggregate.values():
        # Two processes loaded independently. A single pooled load is misleading.
        del result["load_s"]
    print(
        json.dumps(
            {
                "previously_inspected_four": summarize(inspected),
                "previously_uninspected_28": summarize(reserved),
                "combined_32": aggregate,
            },
            indent=2,
        )
    )
