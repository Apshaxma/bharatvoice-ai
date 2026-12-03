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
