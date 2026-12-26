
"""
ÉCLAT — Perceptual Audio Representation Engine

Uses LAION CLAP to extract learned audio embeddings.

The engine compares recordings in the model's
learned audio representation space.

It does NOT claim to calculate musical equivalence,
melodic similarity, or human subjective perception.
"""

import io
from functools import lru_cache
from threading import Lock

import librosa
import numpy as np
import soundfile as sf
import torch

from transformers import ClapModel, ClapProcessor


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MODEL_ID = "laion/clap-htsat-unfused"

CLAP_SAMPLE_RATE = 48_000

CHUNK_DURATION_SECONDS = 10

MAX_DURATION_SECONDS = 30

_model_lock = Lock()


# --------------------------------------------------
# MODEL LOADING
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_clap_model():
    """
    Load the CLAP processor and model once.

    Subsequent requests reuse the same model instance.
    """

    with _model_lock:

        processor = ClapProcessor.from_pretrained(
            MODEL_ID
        )

        model = ClapModel.from_pretrained(
            MODEL_ID
        )

        model.eval()

    return processor, model


# --------------------------------------------------
# SIMILARITY CALCULATION
# --------------------------------------------------

def cosine_similarity(
    embedding_a: np.ndarray,
    embedding_b: np.ndarray,
) -> float:
    """
    Calculate cosine similarity between two embeddings.

    Output range: -1 to 1.
    """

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
# AUDIO DECODING
# --------------------------------------------------

def decode_audio(
    audio_bytes: bytes,
) -> np.ndarray:
    """
    Decode uploaded WAV audio.

    Processing:
    1. Read audio from memory.
    2. Validate duration.
    3. Convert multichannel audio to mono.
    4. Resample to 48 kHz.
    """

    audio, original_sr = sf.read(
        io.BytesIO(audio_bytes),
        dtype="float32",
        always_2d=True,
    )

    if len(audio) == 0:
        raise ValueError(
            "The audio file is empty."
        )

    if original_sr <= 0:
        raise ValueError(
            "Invalid audio sample rate."
        )

    duration = len(audio) / original_sr

    if duration > MAX_DURATION_SECONDS:
        raise ValueError(
            "Audio must be 30 seconds or shorter."
        )

    # Convert stereo/multichannel audio to mono.
    mono = np.mean(
        audio,
        axis=1,
    )

    # Resample to CLAP's expected sample rate.
    if original_sr != CLAP_SAMPLE_RATE:

        mono = librosa.resample(
            mono,
            orig_sr=original_sr,
            target_sr=CLAP_SAMPLE_RATE,
        )

    return np.asarray(
        mono,
        dtype=np.float32,
    )


# --------------------------------------------------
# CHUNKING
# --------------------------------------------------

def split_audio_into_chunks(
    audio: np.ndarray,
) -> list[np.ndarray]:
    """
    Divide audio into non-overlapping 10-second chunks.

    The final shorter chunk is retained.
    """

    chunk_size = (
        CLAP_SAMPLE_RATE
        * CHUNK_DURATION_SECONDS
    )

    chunks = []

    for start in range(
        0,
        len(audio),
        chunk_size,
    ):

        chunk = audio[
            start:start + chunk_size
        ]

        if len(chunk) > 0:
            chunks.append(chunk)

    return chunks


# --------------------------------------------------
# EMBEDDING EXTRACTION
# --------------------------------------------------

def extract_audio_embedding(
    audio: np.ndarray,
) -> np.ndarray:
    """
    Extract a representative CLAP embedding.

    Every chunk is processed independently.

    Chunk embeddings are averaged to create
    one recording-level representation.
    """

    processor, model = load_clap_model()

    chunks = split_audio_into_chunks(
        audio
    )

    if not chunks:
        raise ValueError(
            "No valid audio chunks were produced."
        )

    inputs = processor(
        audios=chunks,
        sampling_rate=CLAP_SAMPLE_RATE,
        return_tensors="pt",
        padding=True,
    )

    with torch.inference_mode():

        chunk_embeddings = model.get_audio_features(
            **inputs
        )

    embeddings = (
        chunk_embeddings
        .detach()
        .cpu()
        .numpy()
    )

    # Aggregate chunk representations.
    recording_embedding = np.mean(
        embeddings,
        axis=0,
    )

    # Normalize the resulting recording vector.
    norm = float(
        np.linalg.norm(recording_embedding)
    )

    if norm == 0:
        raise ValueError(
            "The model produced an empty embedding."
        )

    recording_embedding = (
        recording_embedding / norm
    )

    return recording_embedding.astype(
        np.float32
    )


# --------------------------------------------------
# PERCEPTUAL COMPARISON
# --------------------------------------------------

def compare_perceptual_audio(
    audio_a: bytes,
    audio_b: bytes,
) -> dict:
    """
    Compare two WAV recordings using CLAP embeddings.
    """

    decoded_a = decode_audio(
        audio_a
    )

    decoded_b = decode_audio(
        audio_b
    )

    embedding_a = extract_audio_embedding(
        decoded_a
    )

    embedding_b = extract_audio_embedding(
        decoded_b
    )

    score = cosine_similarity(
        embedding_a,
        embedding_b,
    )

    return {
        "model": MODEL_ID,

        "metric": "cosine_similarity",

        "similarity": round(
            score,
            6,
        ),

        "embedding_dimensions": int(
            embedding_a.shape[0]
        ),

        "method": (
            "Mean-pooled CLAP audio embeddings "
            "with cosine similarity."
        ),

        "interpretation": (
            "This is a similarity score in CLAP's "
            "learned audio representation space. "
            "It is not a calibrated percentage or "
            "a measure of musical equivalence."
        ),
    }
