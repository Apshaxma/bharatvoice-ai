"""Secondary paired diagnostic on the first accepted file per language, +10 dB white noise."""

import argparse
import json
from pathlib import Path
import numpy as np
from evaluate import edits, normalize
from recognize import decode, model_at, recognize

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("model", "corpus", "scores"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    model = model_at(a.model)
    seen = set()
    rng = np.random.default_rng(17)
    for row in map(json.loads, a.scores.open()):
        lang = row["language"]
        if lang in seen or row["inference_s"] is None:
            continue
        seen.add(lang)
        wav = next(a.corpus.glob("*/" + row["id"]))
        x = decode(wav.read_bytes(), "audio/wav")
        noise = rng.normal(size=x.shape).astype("float32")
        noisy = x + noise * np.sqrt(np.mean(x * x) / (10 * np.mean(noise * noise)))
        hyp = recognize(model, noisy, beam=row["beam"])
        print(
            json.dumps(
                dict(
                    id=row["id"],
                    language=lang,
                    reference_words=row["words"],
                    clean_errors=row["word"][0],
                    noise_errors=edits(
                        normalize(row["reference"]).split(),
                        normalize(hyp["text"]).split(),
                    )[0],
                )
            )
        )
