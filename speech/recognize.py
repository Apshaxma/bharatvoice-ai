"""Complete-utterance CPU recognition. Model acquisition is a separate step."""

import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def model_at(directory):
    return WhisperModel(
        str(directory),
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        local_files_only=True,
    )


def decode(data, mime):
    formats = {
        "audio/wav": (b"RIFF", "wav"),
        "audio/webm": (b"\x1aE\xdf\xa3", "matroska"),
        "audio/ogg": (b"OggS", "ogg"),
    }
    spec = formats.get(mime.split(";")[0])
    if not spec or not data.startswith(spec[0]) or len(data) > 8_000_000:
        raise ValueError("Unsupported or oversized recording")
    if spec[1] == "wav" and data[8:12] != b"WAVE":
        raise ValueError("Invalid WAV signature")
    raw = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-protocol_whitelist",
            "pipe",
            "-f",
            spec[1],
            "-i",
            "pipe:0",
            "-t",
            "61",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "s16le",
            "pipe:1",
        ],
        input=data,
        capture_output=True,
        check=True,
        timeout=10,
    ).stdout
    samples = np.frombuffer(raw, dtype="<i2").astype("float32") / 32768
    if not 1600 <= len(samples) <= 960000 or np.sqrt(np.mean(samples**2)) < 0.001:
        raise ValueError("Silent, too short, or longer than 60 seconds")
    return samples


def recognize(model, samples, hint=None, beam=3):
    if hint not in (None, "en", "hi", "mr", "ta"):
        raise ValueError("Unsupported language hint")
    start = time.perf_counter()
    segments, info = model.transcribe(
        samples,
        language=hint,
        beam_size=beam,
        temperature=0,
        condition_on_previous_text=False,
    )
    rows = [dict(start=s.start, end=s.end, text=s.text.strip()) for s in segments]
    elapsed = time.perf_counter() - start
    duration = len(samples) / 16000
    return dict(
        text=" ".join(s["text"] for s in rows),
        segments=rows,
        hint=hint,
        detected=None if hint else info.language,
        probability=None if hint else info.language_probability,
        inference_s=elapsed,
        duration_s=duration,
        rtf=elapsed / duration,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path)
    p.add_argument("wav", type=Path)
    p.add_argument("--hint", choices=["en", "hi", "mr", "ta"])
    a = p.parse_args()
    print(
        json.dumps(
            recognize(
                model_at(a.model), decode(a.wav.read_bytes(), "audio/wav"), a.hint
            ),
            ensure_ascii=False,
        )
    )
