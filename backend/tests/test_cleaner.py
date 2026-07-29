import pandas as pd
from backend.app.services.cleaner import Cleaner


def test_clean_strips_preamble_before_first_section_header():
    cleaner = Cleaner()
    lyrics = "scraped site preamble\n[Verse 1]\nreal lyric line"

    cleaned = cleaner.clean(lyrics, mode="analysis")

    assert "preamble" not in cleaned
    assert "real lyric line" in cleaned


def test_clean_analysis_mode_strips_headers_and_lowercases():
    cleaner = Cleaner()
    lyrics = "[Chorus]\nSHOUTING Loudly"

    cleaned = cleaner.clean(lyrics, mode="analysis")

    assert "[chorus]" not in cleaned
    assert cleaned == cleaned.lower()
    assert "shouting loudly" in cleaned


def test_clean_bot_mode_keeps_section_headers_and_case():
    cleaner = Cleaner()
    lyrics = "[Chorus]\nKeep This Case"

    cleaned = cleaner.clean(lyrics, mode="bot")

    assert "[Chorus]" in cleaned
    assert "Keep This Case" in cleaned


def test_clean_songs_produces_analysis_and_bot_columns():
    cleaner = Cleaner()
    songs = pd.DataFrame([{
        "song_id": "abc123",
        "title": "Test Song",
        "release_date": None,
        "lyrics": "[Verse]\nHello World",
    }])

    cleaned = cleaner.clean_songs(songs)

    assert {"lyrics_analysis", "lyrics_bot"}.issubset(cleaned.columns)
    assert "year" not in cleaned.columns


def test_clean_songs_carries_year_when_present():
    cleaner = Cleaner()
    songs = pd.DataFrame([{
        "song_id": "abc123",
        "title": "Test Song",
        "release_date": "2001-01-01",
        "year": 2001,
        "lyrics": "[Verse]\nHello World",
    }])

    cleaned = cleaner.clean_songs(songs)

    assert "year" in cleaned.columns
    assert cleaned["year"].iloc[0] == 2001
