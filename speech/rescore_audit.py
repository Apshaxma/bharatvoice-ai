"""Independently rescore submitted hypotheses with a scalar edit-distance implementation."""

import json
from pathlib import Path

from evaluate import normalize


def distance(ref, hyp):
    previous = list(range(len(hyp) + 1))
    for i, source in enumerate(ref, 1):
        row = [i]
        for j, target in enumerate(hyp, 1):
            row.append(
                min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (source != target))
            )
        previous = row
    return previous[-1]


if __name__ == "__main__":
    for beam in (1, 3):
        with Path(f"docs/beam-{beam}.jsonl").open() as file:
            rows = list(map(json.loads, file))
        assert len(rows) == 80
        for row in rows:
            ref, hyp = map(normalize, (row["reference"], row["text"]))
            assert (
                distance(ref.split(), hyp.split())
                == row["word"][0]
                == sum(row["word"][1:])
            )
            assert (
                distance(ref.replace(" ", ""), hyp.replace(" ", ""))
                == row["char"][0]
                == sum(row["char"][1:])
            )
        print(f"Beam {beam}: 80 independent edit totals verified.")
