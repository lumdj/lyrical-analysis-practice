import pytest
from backend.app.services.genius_dataset_loader import GeniusDatasetLoader

DATASET_PATH = "backend/data/genius_subset.csv"


@pytest.fixture(scope="module")
def loader():
    return GeniusDatasetLoader(DATASET_PATH)


def test_list_artists_includes_known_artist(loader):
    artists = loader.list_artists()
    assert "Taylor Swift" in artists


def test_get_song_list_returns_expected_schema(loader):
    songs = loader.get_song_list("Taylor Swift", max_songs=10)

    assert not songs.empty
    assert len(songs) <= 10
    expected_cols = {
        "song_id", "title", "album", "release_date",
        "release_date_precision", "year", "genre", "views", "lyrics",
    }
    assert expected_cols.issubset(songs.columns)
    assert songs["lyrics"].str.len().gt(0).all()
    assert songs["year"].notna().all()


def test_get_song_list_deduplicates_titles(loader):
    songs = loader.get_song_list("Bon Jovi", max_songs=200)
    assert songs["title"].str.lower().is_unique


def test_get_song_list_filters_alternate_versions(loader):
    songs = loader.get_song_list("Bon Jovi", max_songs=200)
    assert not songs["title"].str.lower().str.contains("live|remix|acoustic").any()


def test_get_song_list_unknown_artist_returns_empty(loader):
    songs = loader.get_song_list("Definitely Not A Real Artist XYZ")
    assert songs.empty


def test_song_id_is_stable_across_calls(loader):
    first = loader.get_song_list("Cher", max_songs=5)
    second = loader.get_song_list("Cher", max_songs=5)
    assert first["song_id"].tolist() == second["song_id"].tolist()


def test_get_artists_songs_concatenates_multiple_artists(loader):
    combined = loader.get_artists_songs(["Cher", "Johnny Cash"], max_songs=5)
    assert len(combined) <= 10
    assert combined["title"].notna().all()
