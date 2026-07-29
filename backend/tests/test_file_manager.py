import pandas as pd
from backend.app.utils.file_manager import FileManager


def test_save_and_load_roundtrip(tmp_path):
    fm = FileManager(base_dir=str(tmp_path), enable_backups=False)
    df = pd.DataFrame([{"song_id": "1", "title": "A"}, {"song_id": "2", "title": "B"}])

    fm.save_csv("Test Artist", df, "raw")
    loaded = fm.load_csv("Test Artist", "raw")

    assert len(loaded) == 2
    assert set(loaded["song_id"].astype(str)) == {"1", "2"}


def test_save_csv_merges_new_rows_by_unique_key(tmp_path):
    fm = FileManager(base_dir=str(tmp_path), enable_backups=False)
    first = pd.DataFrame([{"song_id": "1", "title": "A"}])
    second = pd.DataFrame([{"song_id": "1", "title": "A"}, {"song_id": "2", "title": "B"}])

    fm.save_csv("Test Artist", first, "raw")
    fm.save_csv("Test Artist", second, "raw")

    loaded = fm.load_csv("Test Artist", "raw")
    assert len(loaded) == 2  # duplicate song_id "1" isn't re-appended


def test_load_csv_missing_file_returns_empty_dataframe(tmp_path):
    fm = FileManager(base_dir=str(tmp_path), enable_backups=False)
    loaded = fm.load_csv("Nobody", "raw")
    assert loaded.empty


def test_load_all_artist_summaries_concatenates_across_artists(tmp_path):
    fm = FileManager(base_dir=str(tmp_path), enable_backups=False)
    fm.save_csv("Artist A", pd.DataFrame([{"artist": "Artist A", "num_songs": 3}]), "artist_summary")
    fm.save_csv("Artist B", pd.DataFrame([{"artist": "Artist B", "num_songs": 5}]), "artist_summary")

    combined = fm.load_all_artist_summaries()
    assert set(combined["artist"]) == {"Artist A", "Artist B"}
