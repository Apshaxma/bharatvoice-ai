"""Download pinned public evaluation inputs. No arbitrary URLs or archive extraction."""

import argparse
import concurrent.futures
import hashlib
import tarfile
import urllib.request
from pathlib import Path

FLEURS = "https://huggingface.co/datasets/google/fleurs/resolve/70bb2e84b976b7e960aa89f1c648e09c59f894dd/data/"
MODEL = "https://huggingface.co/Systran/faster-whisper-tiny/resolve/d90ca5fe260221311c53c58e660288d3deb8d356/"


def corpus(root, lang, offset=0, limit=20):
    folder = root / lang
    folder.mkdir(parents=True, exist_ok=True)
    base = FLEURS + lang + "/"
    with urllib.request.urlopen(base + "test.tsv", timeout=60) as res:
        (folder / "test.tsv").write_bytes(res.read())
    count = 0
    with (
        urllib.request.urlopen(
            base + "audio/test.tar.gz?download=true", timeout=90
        ) as res,
        tarfile.open(fileobj=res, mode="r|gz") as archive,
    ):
        for item in archive:
            if item.isfile() and item.name.endswith(".wav"):
                count += 1
                if count <= offset:
                    continue
                content = archive.extractfile(item).read(8_000_001)
                if len(content) > 8_000_000:
                    raise ValueError("Large corpus item")
                (folder / Path(item.name).name).write_bytes(content)
                if count == offset + limit:
                    break
    if count != offset + limit:
        raise ValueError("Incomplete corpus")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=["model", "corpus"])
    p.add_argument("directory", type=Path)
    p.add_argument(
        "--holdout", action="store_true", help="Corpus archive members 21–28"
    )
    p.add_argument(
        "--base", action="store_true", help="Acquire the pinned base checkpoint"
    )
    a = p.parse_args()
    a.directory.mkdir(parents=True, exist_ok=True)
    if a.kind == "corpus":
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(
                pool.map(
                    lambda lang: corpus(a.directory, lang, 20, 8)
                    if a.holdout
                    else corpus(a.directory, lang),
                    ["en_us", "hi_in", "mr_in", "ta_in"],
                )
            )
    else:
        checkpoint = MODEL
        checksums = "model.sha256"
        if a.base:
            checkpoint = "https://huggingface.co/Systran/faster-whisper-base/resolve/ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66/"
            checksums = "model-base.sha256"
        for line in Path(__file__).with_name(checksums).read_text().splitlines():
            digest, name = line.split()
            with urllib.request.urlopen(
                checkpoint + name + "?download=true", timeout=120
            ) as response:
                data = response.read(160_000_000)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Checksum mismatch: " + name)
            (a.directory / name).write_bytes(data)
