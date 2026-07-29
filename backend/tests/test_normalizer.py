import pandas as pd
import pytest
from backend.app.utils.metrics_normalizer import MetricsNormalizer


@pytest.fixture
def artist_summary_df():
    return pd.DataFrame([
        {"artist": "Artist A", "sentiment_compound": 0.8, "vocab_richness": 0.9,
         "repetition_ratio": 0.1, "rhyme_density": 0.5, "avg_line_len": 6.0,
         "emotion_joy": 10},
        {"artist": "Artist B", "sentiment_compound": -0.2, "vocab_richness": 0.3,
         "repetition_ratio": 0.6, "rhyme_density": 0.1, "avg_line_len": 4.0,
         "emotion_joy": 2},
    ])


def test_get_normalizes_sentiment_into_zero_one_range(artist_summary_df):
    normalizer = MetricsNormalizer(level="artist")
    result = normalizer.get(artist_summary_df, "Artist A")
    assert 0 <= result["normalized"]["sentiment"] <= 1


def test_get_is_case_insensitive_on_artist_name(artist_summary_df):
    normalizer = MetricsNormalizer(level="artist")
    result = normalizer.get(artist_summary_df, "artist a")
    assert result["artist"] == "Artist A"


def test_get_raises_for_unknown_artist(artist_summary_df):
    normalizer = MetricsNormalizer(level="artist")
    with pytest.raises(ValueError):
        normalizer.get(artist_summary_df, "Nonexistent Artist")


def test_invalid_level_raises():
    with pytest.raises(ValueError):
        MetricsNormalizer(level="album")
