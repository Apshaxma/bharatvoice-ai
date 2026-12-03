"""Evaluate frozen recording manifests without changing scoring rules."""

import argparse
import hashlib
import json
import random
import time
from pathlib import Path

from evaluate import edits, normalize
from recognize import decode, model_at, recognize


def main():
    p = argparse.ArgumentParser()
    for name in ("model", "corpus", "manifest"):
        p.add_argument(name, type=Path)
    p.add_argument("--force", action="store_true")
    p.add_argument("--threads", type=int, default=4)
    args = p.parse_args()
    start = time.perf_counter()
    model = model_at(args.model, threads=args.threads)
    load = time.perf_counter() - start
    rows = list(map(json.loads, args.manifest.open()))
    random.Random(43).shuffle(rows)
    for row in rows:
        wav = next(args.corpus.glob("*/" + row["id"]))
        data = wav.read_bytes()
        assert hashlib.sha256(data).hexdigest() == row["sha256"]
        start = time.perf_counter()
        try:
            samples = decode(data, "audio/wav")
        except (ValueError, RuntimeError) as exc:
            result = dict(
                text="", detected=None, inference_s=None, rtf=None, error=str(exc)
            )
            prep = time.perf_counter() - start
        else:
            prep = time.perf_counter() - start
            result = recognize(model, samples, row["language"] if args.force else None)
        ref, hyp = map(normalize, (row["reference"], result["text"]))
        result.update(
            word=edits(ref.split(), hyp.split()),
            words=len(ref.split()),
            char=edits(ref.replace(" ", ""), hyp.replace(" ", "")),
            chars=len(ref.replace(" ", "")),
            raw_word=edits(row["reference"].split(), result["text"].split()),
            preprocess_s=prep,
            load_s=load,
        )
        print(json.dumps({**row, **result}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
