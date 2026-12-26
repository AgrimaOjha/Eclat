
"""
ÉCLAT — Perceptual Audio Representation Engine

Delegates CLAP inference to the ÉCLAT Hugging Face ZeroGPU Space.
The API service does not load PyTorch or Transformers.
"""

import json
import os
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MODEL_ID = "laion/clap-htsat-unfused"
CLAP_SAMPLE_RATE = 48_000
CHUNK_DURATION_SECONDS = 10
MAX_DURATION_SECONDS = 30

DEFAULT_SPACE_URL = (
    "https://agriiii-eclat-perceptual-engine.hf.space"
)


def _space_url() -> str:
    return os.getenv(
        "ECLAT_CLAP_SPACE_URL",
        DEFAULT_SPACE_URL,
    ).rstrip("/")


def _headers(content_type: str | None = None) -> dict:
    headers = {}

    if content_type:
        headers["Content-Type"] = content_type

    token = os.getenv("HF_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def _timeout() -> int:
    return int(
        os.getenv("ECLAT_CLAP_TIMEOUT_SECONDS", "180")
    )


# --------------------------------------------------
# SIMILARITY UTILITY
# --------------------------------------------------

def cosine_similarity(
    embedding_a: np.ndarray,
    embedding_b: np.ndarray,
) -> float:
    """Calculate cosine similarity between two embeddings."""

    a = np.asarray(
        embedding_a,
        dtype=np.float32,
    ).reshape(-1)

    b = np.asarray(
        embedding_b,
        dtype=np.float32,
    ).reshape(-1)

    if a.shape != b.shape:
        raise ValueError(
            "Embedding dimensions must match."
        )

    if (
        not np.all(np.isfinite(a))
        or not np.all(np.isfinite(b))
    ):
        raise ValueError(
            "Embeddings must contain finite values."
        )

    norm_a = float(np.linalg.norm(a))
    norm_b = float(np.linalg.norm(b))

    if norm_a == 0 or norm_b == 0:
        raise ValueError(
            "Cannot compare zero-length embeddings."
        )

    score = float(
        np.dot(a, b) / (norm_a * norm_b)
    )

    return float(
        np.clip(score, -1.0, 1.0)
    )


# --------------------------------------------------
# CHUNKING UTILITY
# --------------------------------------------------

def split_audio_into_chunks(
    audio: np.ndarray,
) -> list[np.ndarray]:
    """Split 48 kHz audio into non-overlapping 10-second chunks."""

    chunk_size = (
        CLAP_SAMPLE_RATE * CHUNK_DURATION_SECONDS
    )

    return [
        audio[start:start + chunk_size]
        for start in range(0, len(audio), chunk_size)
        if len(audio[start:start + chunk_size]) > 0
    ]


# --------------------------------------------------
# HUGGING FACE SPACE COMMUNICATION
# --------------------------------------------------

def _upload_audio(
    audio_bytes: bytes,
    filename: str,
) -> str:
    """Upload one WAV file to the Gradio Space."""

    boundary = uuid.uuid4().hex

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="files"; '
        f'filename="{filename}"\r\n'
        "Content-Type: audio/wav\r\n\r\n"
    ).encode("utf-8")

    body += audio_bytes
    body += f"\r\n--{boundary}--\r\n".encode("utf-8")

    request = Request(
        f"{_space_url()}/gradio_api/upload",
        data=body,
        headers=_headers(
            f"multipart/form-data; boundary={boundary}"
        ),
        method="POST",
    )

    try:
        with urlopen(request, timeout=_timeout()) as response:
            paths = json.loads(response.read())
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not upload audio to the CLAP service."
        ) from exc

    if not isinstance(paths, list) or not paths:
        raise RuntimeError(
            "The CLAP service returned an invalid upload response."
        )

    return paths[0]


def _submit_comparison(
    path_a: str,
    path_b: str,
) -> str:
    """Submit uploaded audio paths to the Gradio comparison endpoint."""

    payload = {
        "audio_a": {
            "path": path_a,
            "meta": {"_type": "gradio.FileData"},
        },
        "audio_b": {
            "path": path_b,
            "meta": {"_type": "gradio.FileData"},
        },
    }

    request = Request(
        f"{_space_url()}/gradio_api/call/v2/compare_files",
        data=json.dumps(payload).encode("utf-8"),
        headers=_headers("application/json"),
        method="POST",
    )

    try:
        with urlopen(request, timeout=_timeout()) as response:
            result = json.loads(response.read())
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not submit the CLAP comparison."
        ) from exc

    event_id = result.get("event_id")

    if not event_id:
        raise RuntimeError(
            "The CLAP service did not return an event ID."
        )

    return event_id


def _fetch_comparison_result(event_id: str) -> dict:
    """Read the SSE stream and extract its completed JSON result."""

    request = Request(
        f"{_space_url()}/gradio_api/call/compare_files/{event_id}",
        headers=_headers(),
        method="GET",
    )

    try:
        with urlopen(request, timeout=_timeout()) as response:
            stream = response.read().decode("utf-8")

    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not retrieve the CLAP comparison result."
        ) from exc

    current_event = None
    data_lines = []

    for line in stream.splitlines() + [""]:

        if line.startswith("event:"):
            current_event = line[len("event:"):].strip()

        elif line.startswith("data:"):
            data_lines.append(
                line[len("data:"):].strip()
            )

        elif not line:

            if current_event == "complete":

                try:
                    output = json.loads(
                        "\n".join(data_lines)
                    )

                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        "The CLAP service returned invalid JSON."
                    ) from exc

                if isinstance(output, list) and len(output) == 1:
                    output = output[0]

                if not isinstance(output, dict):
                    raise RuntimeError(
                        "The CLAP service returned an unexpected result."
                    )

                if output.get("error"):
                    raise RuntimeError(
                        "CLAP analysis failed: "
                        + str(output["error"])
                    )

                return output

            if current_event == "error":

                error_message = "\n".join(data_lines)

                raise RuntimeError(
                    "The CLAP service reported an inference error: "
                    + error_message
                )

            current_event = None
            data_lines = []

    raise RuntimeError(
        "The CLAP service ended without a completed result."
    )


# --------------------------------------------------
# PERCEPTUAL COMPARISON
# --------------------------------------------------

def compare_perceptual_audio(
    audio_a: bytes,
    audio_b: bytes,
) -> dict:
    """
    Compare two WAV recordings using remote LAION CLAP inference.
    """

    path_a = _upload_audio(
        audio_a,
        "track_a.wav",
    )

    path_b = _upload_audio(
        audio_b,
        "track_b.wav",
    )

    event_id = _submit_comparison(
        path_a,
        path_b,
    )

    return _fetch_comparison_result(event_id)
