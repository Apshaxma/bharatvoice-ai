import io
import wave
import numpy as np
import pytest
from evaluate import edits, normalize
from recognize import decode


def wav(samples, rate):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", ""))
        f.writeframes(samples.astype("<i2").tobytes())
    return buf.getvalue()


def test_decodes_resamples():
    assert len(decode(wav(np.sin(np.arange(8000)) * 3000, 8000), "audio/wav")) == 16000


@pytest.mark.parametrize(
    "data,mime",
    [
        (b"RIFFjunk", "audio/wav"),
        (b"", "audio/webm"),
        (b"OggS", "audio/mp4"),
        (wav(np.zeros(16000), 16000), "audio/wav"),
    ],
)
def test_rejection(data, mime):
    with pytest.raises(ValueError):
        decode(data, mime)


def test_edits():
    assert edits(["a", "b"], ["a", "c"]) == (1, 1, 0, 0)
    assert edits("ab", "") == (2, 0, 0, 2)
    assert edits("", "ab") == (2, 0, 2, 0)
    assert normalize("नहीं, २ Pune!") == "नहीं २ pune"


def test_service_origin_and_host():
    from server import Handler
    from types import SimpleNamespace

    request = SimpleNamespace(
        path="/transcribe",
        headers={"Host": "127.0.0.1:8765", "Origin": "http://127.0.0.1:5173"},
    )
    assert Handler.authorized(request)
    request.headers["Origin"] = "https://example.invalid"
    assert not Handler.authorized(request)


def test_invalid_language_before_model_access():
    from recognize import recognize

    with pytest.raises(ValueError):
        recognize(None, np.zeros(16000), "invalid")


def test_quiet_audio_is_preserved_and_gain_is_bounded():
    source = wav(np.sin(np.arange(16000) / 8) * 24, 16000)
    samples = decode(source, "audio/wav")
    assert len(samples) == 16000
    assert 0.01 < np.sqrt(np.mean(samples**2)) < 0.021
    assert np.max(np.abs(samples)) < 0.98


def test_decoded_duration_limit():
    source = wav(np.sin(np.arange(16000 * 61) / 8) * 3000, 16000)
    with pytest.raises(ValueError, match="duration"):
        decode(source, "audio/wav")


def test_http_rejects_foreign_origin_bad_host_size_and_busy_slot():
    from contextlib import closing
    from http.client import HTTPConnection
    from http.server import ThreadingHTTPServer
    from threading import Thread

    from server import ORIGIN, SLOT, Handler

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def request(method, *, host="127.0.0.1:8765", origin=ORIGIN, size="1"):
            with closing(
                HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            ) as connection:
                connection.request(
                    method,
                    "/transcribe",
                    headers={"Host": host, "Origin": origin, "Content-Length": size},
                )
                response = connection.getresponse()
                response.read()
                return response.status

        try:
            assert request("OPTIONS") == 200
            assert request("OPTIONS", origin="https://example.invalid") == 403
            assert request("OPTIONS", host="example.invalid") == 403
            assert request("POST", size="8000001") == 413
            with SLOT:
                assert request("POST") == 429
        finally:
            server.shutdown()
            thread.join(timeout=5)
