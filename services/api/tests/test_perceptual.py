
import numpy as np
import pytest

from app.perceptual import (
    cosine_similarity,
    split_audio_into_chunks,
)


def test_identical_embeddings_have_similarity_one():

    embedding = np.array(
        [1.0, 2.0, 3.0]
    )

    result = cosine_similarity(
        embedding,
        embedding,
    )

    assert result == pytest.approx(1.0)


def test_orthogonal_embeddings_have_similarity_zero():

    embedding_a = np.array(
        [1.0, 0.0]
    )

    embedding_b = np.array(
        [0.0, 1.0]
    )

    result = cosine_similarity(
        embedding_a,
        embedding_b,
    )

    assert result == pytest.approx(0.0)


def test_opposite_embeddings_have_similarity_minus_one():

    embedding_a = np.array(
        [1.0, 0.0]
    )

    embedding_b = np.array(
        [-1.0, 0.0]
    )

    result = cosine_similarity(
        embedding_a,
        embedding_b,
    )

    assert result == pytest.approx(-1.0)


def test_mismatched_dimensions_raise_error():

    embedding_a = np.array(
        [1.0, 2.0]
    )

    embedding_b = np.array(
        [1.0, 2.0, 3.0]
    )

    with pytest.raises(ValueError):

        cosine_similarity(
            embedding_a,
            embedding_b,
        )


def test_zero_embedding_raises_error():

    embedding_a = np.array(
        [0.0, 0.0]
    )

    embedding_b = np.array(
        [1.0, 0.0]
    )

    with pytest.raises(ValueError):

        cosine_similarity(
            embedding_a,
            embedding_b,
        )


def test_audio_is_split_into_ten_second_chunks():

    audio = np.zeros(
        25 * 48_000,
        dtype=np.float32,
    )

    chunks = split_audio_into_chunks(
        audio
    )

    assert len(chunks) == 3

    assert len(chunks[0]) == 10 * 48_000

    assert len(chunks[1]) == 10 * 48_000

    assert len(chunks[2]) == 5 * 48_000


def test_short_audio_remains_one_chunk():

    audio = np.zeros(
        5 * 48_000,
        dtype=np.float32,
    )

    chunks = split_audio_into_chunks(
        audio
    )

    assert len(chunks) == 1

    assert len(chunks[0]) == 5 * 48_000


def test_empty_audio_produces_no_chunks():

    audio = np.array(
        [],
        dtype=np.float32,
    )

    chunks = split_audio_into_chunks(
        audio
    )

    assert len(chunks) == 0
