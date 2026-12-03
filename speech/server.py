"""Loopback-only inference API for the Vite workspace."""

import argparse
import hashlib
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ORIGIN = "http://127.0.0.1:5173"
SLOT = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(12)

    def log_message(self, *args):
        pass

    def authorized(self):
        return (
            self.headers.get("Host") == "127.0.0.1:8765"
            and self.headers.get("Origin") == ORIGIN
            and self.path == "/transcribe"
        )

    def reply(self, code, body):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", ORIGIN)
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Language")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_OPTIONS(self):
        self.reply(200 if self.authorized() else 403, {})

    def do_POST(self):
        if not self.authorized():
            return self.reply(403, {"error": "Invalid local origin"})
        length = self.headers.get("Content-Length", "")
        if not length.isdecimal() or not 0 < int(length) <= 8_000_000:
            return self.reply(413, {"error": "Recording size outside allowed range"})
        if not SLOT.acquire(blocking=False):
            return self.reply(429, {"error": "Recognizer busy"})
        try:
            data = self.rfile.read(int(length))
            if len(data) != int(length):
                raise ValueError()
            result = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("worker.py")),
                    str(self.server.model_dir),
                    self.headers.get("Content-Type", ""),
                    self.headers.get("X-Language", "auto"),
                ],
                input=data,
                capture_output=True,
                timeout=75,
                check=True,
            )
            body = json.loads(result.stdout)
            self.reply(422 if "error" in body else 200, body)
        except subprocess.TimeoutExpired:
            self.reply(504, {"error": "Inference timed out"})
        except (OSError, ValueError, subprocess.CalledProcessError):
            self.reply(
                422,
                {
                    "error": "Audio could not be processed. Check model setup or type your turn."
                },
            )
        finally:
            SLOT.release()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path)
    args = p.parse_args()
    if not (args.model / "model.bin").is_file():
        p.error("Expected a downloaded Faster Whisper model directory")
    for line in Path(__file__).with_name("model.sha256").read_text().splitlines():
        digest, name = line.split()
        with (args.model / name).open("rb") as artifact:
            if hashlib.file_digest(artifact, "sha256").hexdigest() != digest:
                p.error("Model checksum mismatch")
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    server.model_dir = args.model.resolve()
    server.serve_forever()
