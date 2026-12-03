"""Summarize a frozen audit run and apply the predeclared model selection."""

import argparse
import json
import math
import statistics
from pathlib import Path


def summarize(rows):
    report = {}
    for language in ("en", "hi", "mr", "ta", "all"):
        subset = [r for r in rows if language in (r["language"], "all")]
        if not subset:
            continue
        accepted = [r for r in subset if r["inference_s"] is not None]
        scores = {
            "n": len(subset),
            "words": sum(r["words"] for r in subset),
            "chars": sum(r["chars"] for r in subset),
            "SID": [sum(r["word"][i] for r in subset) for i in (1, 2, 3)],
            "rejected": len(subset) - len(accepted),
            "empty": sum(not r["text"] for r in subset),
            "lid": sum(r["detected"] == r["language"] for r in subset),
        }
        for metric, counts, denom in (
            ("wer", "word", "words"),
            ("cer", "char", "chars"),
        ):
            scores[metric] = round(
                100 * sum(r[counts][0] for r in subset) / scores[denom], 2
            )
        for key in ("preprocess_s", "inference_s", "rtf"):
            values = sorted(r[key] for r in subset if r[key] is not None)
            scores[key] = (
                [
                    round(statistics.median(values), 3),
                    round(values[math.ceil(0.95 * len(values)) - 1], 3),
                ]
                if values
                else []
            )
        scores["load_s"] = round(subset[0]["load_s"], 3)
        if "raw_word" in subset[0]:
            scores["raw_wer"] = round(
                100
                * sum(r["raw_word"][0] for r in subset)
                / sum(len(r["reference"].split()) for r in subset),
                2,
            )
        report[language] = scores
    return report


def select(tiny, base):
    return (
        "base"
        if (
            tiny["all"]["wer"] - base["all"]["wer"] >= 5
            and base["all"]["rtf"][0] <= 1.5
            and all(
                base[language]["wer"] - tiny[language]["wer"] <= 20
                for language in ("en", "hi", "mr", "ta")
            )
        )
        else "tiny"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--select", action="store_true")
    args = parser.parse_args()
    reports = {p.stem: summarize(list(map(json.loads, p.open()))) for p in args.paths}
    if args.select:
        assert all(r["all"]["n"] == 4 for r in reports.values())
        print(select(reports["tiny-auto"], reports["base-auto"]))
    else:
        print(json.dumps(reports, indent=2))
