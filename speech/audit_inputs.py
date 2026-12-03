"""Check candidate input provenance and compare model-native and FFmpeg decoding."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import av
from recognize import decode

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    seen = set()
    for row in map(json.loads, args.manifest.open()):
        wav = next(args.corpus.glob("*/" + row["id"]))
        with (wav.parent / "test.tsv").open() as table:
            ref = next(
                r
                for r in csv.reader(table, delimiter="\t", quoting=csv.QUOTE_NONE)
                if r[1] == wav.name
            )
        data = wav.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == row["sha256"] and digest not in seen
        seen.add(digest)
        assert ref[2] == row["reference"] and ref[0] == row["group"]
        assert wav.parent.name.startswith(row["language"] + "_")
        with av.open(str(wav)) as container:
            rate = container.streams.audio[0].sample_rate
            channels = container.streams.audio[0].channels
            resampler = av.AudioResampler(format="flt", layout="mono", rate=16000)
            decoded = [
                frame.to_ndarray().ravel()
                for original in container.decode(audio=0)
                for frame in resampler.resample(original)
            ]
            decoded.extend(
                frame.to_ndarray().ravel() for frame in resampler.resample(None)
            )
        direct = np.concatenate(decoded)
        rms = float(np.sqrt(np.mean(direct**2)))
        processed = decode(data, "audio/wav")
        correlation = (
            np.corrcoef(direct, processed)[0, 1]
            if len(direct) == len(processed)
            else None
        )
        print(
            json.dumps(
                dict(
                    id=wav.name,
                    language=row["language"],
                    sample_rate=rate,
                    channels=channels,
                    duration_s=len(direct) / 16000,
                    pipeline_duration_s=len(processed) / 16000,
                    original_rms=rms,
                    original_peak=float(np.max(np.abs(direct))),
                    correlation=correlation,
                )
            )
        )
