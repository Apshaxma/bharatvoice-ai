"""Frozen FLEURS test protocol. Same recordings, auto language, greedy/beam 3."""

import argparse
import csv
import hashlib
import json
import time
import unicodedata
from pathlib import Path
from recognize import decode, model_at, recognize


def normalize(s):
    return " ".join(
        "".join(
            " " if unicodedata.category(c).startswith("P") else c
            for c in unicodedata.normalize("NFC", s).casefold()
        ).split()
    )


def edits(ref, hyp):
    # Tuple ordering breaks equal-cost ties by S, I, D counts.
    prev = [(j, 0, j, 0) for j in range(len(hyp) + 1)]
    for i, a in enumerate(ref, 1):
        row = [(i, 0, 0, i)]
        for j, b in enumerate(hyp, 1):
            n, s, k, d = prev[j - 1]
            sub = (n + (a != b), s + (a != b), k, d)
            n, s, k, d = row[-1]
            ins = (n + 1, s, k + 1, d)
            n, s, k, d = prev[j]
            delete = (n + 1, s, k, d + 1)
            row.append(min(sub, ins, delete))
        prev = row
    return prev[-1]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("model", "corpus", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--beam", type=int, choices=[1, 3], default=1)
    a = p.parse_args()
    start = time.perf_counter()
    model = model_at(a.model)
    load = time.perf_counter() - start
    with a.output.open("x") as out:
        for directory in sorted(a.corpus.iterdir()):
            with (directory / "test.tsv").open() as f:
                refs = {
                    r[1]: r
                    for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                }
            for wav in sorted(directory.glob("*.wav"))[:20]:
                group, _, reference, *_ = refs[wav.name]
                data = wav.read_bytes()
                start = time.perf_counter()
                error = None
                try:
                    samples = decode(data, "audio/wav")
                except ValueError as exc:
                    error = str(exc)
                prep = time.perf_counter() - start
                result = (
                    dict(
                        text="",
                        segments=[],
                        detected=None,
                        probability=None,
                        inference_s=None,
                        duration_s=int(refs[wav.name][5]) / 16000,
                        rtf=None,
                        error=error,
                    )
                    if error
                    else recognize(model, samples, beam=a.beam)
                )
                ref, hyp = map(normalize, (reference, result["text"]))
                record = dict(
                    id=wav.name,
                    group=group,
                    language=directory.name[:2],
                    reference=reference,
                    sha256=hashlib.sha256(data).hexdigest(),
                    beam=a.beam,
                    load_s=load,
                    preprocess_s=prep,
                    word=edits(ref.split(), hyp.split()),
                    words=len(ref.split()),
                    char=edits(ref.replace(" ", ""), hyp.replace(" ", "")),
                    chars=len(ref.replace(" ", "")),
                    **result,
                )
                print(json.dumps(record, ensure_ascii=False), file=out, flush=True)
