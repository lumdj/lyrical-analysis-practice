import pytest
import pandas as pd
from backend.app.services.analyzer import Analyzer


@pytest.fixture(scope="module")
def analyzer():
    return Analyzer()


@pytest.fixture
def sample_clean_songs():
    return pd.DataFrame([
        {
            "song_id": "song-1",
            "title": "Song One",
            "release_date": None,
            "lyrics_analysis": "i love this bright and happy day it makes me smile",
            "lyrics_bot": "[Verse]\nI love this bright and happy day\nIt makes me smile",
        },
        {
            "song_id": "song-2",
            "title": "Song Two",
            "release_date": None,
            "lyrics_analysis": "dark and sad rain falls again tonight alone",
            "lyrics_bot": "[Verse]\nDark and sad, rain falls again\nTonight, alone",
        },
    ])


def test_analyze_songs_returns_expected_columns(analyzer, sample_clean_songs):
    result = analyzer.analyze_songs(sample_clean_songs)

    assert list(result.columns) == analyzer.COLUMN_ORDER
    assert len(result) == 2


def test_analyze_songs_vocab_richness_between_zero_and_one(analyzer, sample_clean_songs):
    result = analyzer.analyze_songs(sample_clean_songs)
    assert result["vocab_richness"].between(0, 1).all()


def test_aggregate_artists_averages_song_level_metrics_without_year(analyzer, sample_clean_songs):
    analyzed = analyzer.analyze_songs(sample_clean_songs)
    combined = pd.concat(
        [sample_clean_songs[["title", "release_date"]].reset_index(drop=True),
         analyzed.reset_index(drop=True)],
        axis=1,
    )

    summary = analyzer.aggregate_artists(combined.to_dict(orient="records"), artist_name="Test Artist")
    row = summary.iloc[0]

    assert len(summary) == 1
    assert row["artist"] == "Test Artist"
    assert row["num_songs"] == 2
    assert row["earliest_year"] is None
    assert row["latest_year"] is None
    # Metrics should be real averages derived from the songs, not NaN/zero placeholders
    assert row["vocab_richness"] > 0


def test_aggregate_by_year_skips_gracefully_when_no_year_column(analyzer, sample_clean_songs):
    analyzed = analyzer.analyze_songs(sample_clean_songs)
    year_summary = analyzer.aggregate_by_year(analyzed.to_dict(orient="records"))
    assert year_summary.empty
