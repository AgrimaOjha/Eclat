import json

from app import perceptual


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return self.body


def test_upload_audio_sends_multipart_request(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return FakeResponse(b'["/tmp/audio.wav"]')

    monkeypatch.setattr(perceptual, "urlopen", fake_urlopen)

    result = perceptual._upload_audio(
        b"fake-wav-data",
        "track_a.wav",
    )

    request = captured["request"]

    assert result == "/tmp/audio.wav"
    assert request.full_url.endswith("/gradio_api/upload")
    assert request.method == "POST"
    assert b"fake-wav-data" in request.data
    assert b"track_a.wav" in request.data
    assert captured["timeout"] == 180


def test_submit_comparison_sends_file_paths(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["request"] = request
        return FakeResponse(b'{"event_id":"test-event-123"}')

    monkeypatch.setattr(perceptual, "urlopen", fake_urlopen)

    result = perceptual._submit_comparison(
        "/tmp/a.wav",
        "/tmp/b.wav",
    )

    payload = json.loads(captured["request"].data)

    assert result == "test-event-123"
    assert captured["request"].method == "POST"
    assert captured["request"].full_url.endswith(
        "/gradio_api/call/v2/compare_files"
    )
    assert payload["audio_a"]["path"] == "/tmp/a.wav"
    assert payload["audio_b"]["path"] == "/tmp/b.wav"
    assert payload["audio_a"]["meta"]["_type"] == "gradio.FileData"


def test_fetch_comparison_result_parses_sse(monkeypatch):
    result = {
        "model": "laion/clap-htsat-unfused",
        "metric": "cosine_similarity",
        "similarity": 0.929545,
        "embedding_dimensions": 512,
    }

    stream = (
        "event: complete\n"
        f"data: {json.dumps([result])}\n"
        "\n"
    ).encode("utf-8")

    monkeypatch.setattr(
        perceptual,
        "urlopen",
        lambda request, timeout: FakeResponse(stream),
    )

    response = perceptual._fetch_comparison_result(
        "test-event-123"
    )

    assert response == result


def test_fetch_comparison_result_handles_inference_error(
    monkeypatch,
):
    stream = (
        "event: error\n"
        "data: inference failed\n"
        "\n"
    ).encode("utf-8")

    monkeypatch.setattr(
        perceptual,
        "urlopen",
        lambda request, timeout: FakeResponse(stream),
    )

    import pytest

    with pytest.raises(RuntimeError, match="inference error"):
        perceptual._fetch_comparison_result("failed-event")


def test_compare_perceptual_audio_runs_full_remote_flow(
    monkeypatch,
):
    calls = []

    monkeypatch.setattr(
        perceptual,
        "_upload_audio",
        lambda data, filename: (
            calls.append(("upload", filename, data))
            or f"/tmp/{filename}"
        ),
    )

    monkeypatch.setattr(
        perceptual,
        "_submit_comparison",
        lambda path_a, path_b: (
            calls.append(("submit", path_a, path_b))
            or "event-123"
        ),
    )

    monkeypatch.setattr(
        perceptual,
        "_fetch_comparison_result",
        lambda event_id: (
            calls.append(("fetch", event_id))
            or {"similarity": 0.95}
        ),
    )

    result = perceptual.compare_perceptual_audio(
        b"audio-a",
        b"audio-b",
    )

    assert result == {"similarity": 0.95}
    assert calls == [
        ("upload", "track_a.wav", b"audio-a"),
        ("upload", "track_b.wav", b"audio-b"),
        ("submit", "/tmp/track_a.wav", "/tmp/track_b.wav"),
        ("fetch", "event-123"),
    ]
