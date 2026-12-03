"""Aggregate score files produced by evaluate.py. Nearest-rank p95; median p50."""

import json
import math
import statistics
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def summarize(rows):
    def metric(k, den):
        return round(100 * sum(r[k][0] for r in rows) / sum(r[den] for r in rows), 2)

    def timing(k):
        values = sorted(r[k] for r in rows if r[k] is not None)
        return [
            round(statistics.median(values), 3),
            round(values[math.ceil(0.95 * len(values)) - 1], 3),
        ]

    return dict(
        n=len(rows),
        wer=metric("word", "words"),
        cer=metric("char", "chars"),
        word_SID=[sum(r["word"][i] for r in rows) for i in [1, 2, 3]],
        id_correct=sum(r["detected"] == r["language"] for r in rows),
        empty=sum(not r["text"] for r in rows),
        timed=sum(r["rtf"] is not None for r in rows),
        inference=timing("inference_s"),
        rtf=timing("rtf"),
        preprocess=timing("preprocess_s"),
    )


if __name__ == "__main__":
    summary = {}
    for beam in [1, 3]:
        rows = [json.loads(line) for line in (ROOT / f"docs/beam-{beam}.jsonl").open()]
        assert Counter(r["language"] for r in rows) == {
            "en": 20,
            "mr": 20,
            "hi": 20,
            "ta": 20,
        }
        assert len({r["sha256"] for r in rows}) == 80
        summary[str(beam)] = {
            language: summarize([r for r in rows if r["language"] == language])
            for language in ["en", "hi", "mr", "ta"]
        }
        summary[str(beam)]["all"] = summarize(rows)
    a, b = [summary[k]["all"] for k in ("1", "3")]
    beam = (
        "3" if a["wer"] - b["wer"] >= 2 and b["rtf"][0] <= 1.25 * a["rtf"][0] else "1"
    )
    (ROOT / "docs/metrics.json").write_text(
        json.dumps({"default_beam": int(beam), "results": summary}, indent=2) + "\n"
    )
    (ROOT / "src/speechResults.json").write_text(
        json.dumps(
            [
                dict(language=language, **v)
                for language, v in summary[beam].items()
                if language != "all"
            ],
            indent=2,
        )
        + "\n"
    )
