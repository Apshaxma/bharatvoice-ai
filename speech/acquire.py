"""Download pinned public evaluation inputs. No arbitrary URLs or archive extraction."""

import argparse
import concurrent.futures
import hashlib
import tarfile
import urllib.request
from pathlib import Path

FLEURS = "https://huggingface.co/datasets/google/fleurs/resolve/70bb2e84b976b7e960aa89f1c648e09c59f894dd/data/"
MODEL = "https://huggingface.co/Systran/faster-whisper-tiny/resolve/d90ca5fe260221311c53c58e660288d3deb8d356/"


def corpus(root, lang):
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
                content = archive.extractfile(item).read(8_000_001)
                if len(content) > 8_000_000:
                    raise ValueError("Large corpus item")
                (folder / Path(item.name).name).write_bytes(content)
                count += 1
                if count == 20:
                    break
    if count != 20:
        raise ValueError("Incomplete corpus")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=["model", "corpus"])
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    a.directory.mkdir(parents=True, exist_ok=True)
    if a.kind == "corpus":
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(
                pool.map(
                    lambda lang: corpus(a.directory, lang),
                    ["en_us", "hi_in", "mr_in", "ta_in"],
                )
            )
    else:
        for line in Path(__file__).with_name("model.sha256").read_text().splitlines():
            digest, name = line.split()
            with urllib.request.urlopen(
                MODEL + name + "?download=true", timeout=120
            ) as response:
                data = response.read(100_000_000)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Checksum mismatch: " + name)
            (a.directory / name).write_bytes(data)
