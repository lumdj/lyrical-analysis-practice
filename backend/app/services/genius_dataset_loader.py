import uuid
import pandas as pd


# ---------------------------------------------------------------------------
# Alternate-track filter tags (same filtering behavior the pipeline has
# always used, kept identical across dataset sources)
# ---------------------------------------------------------------------------
ALTERNATE_TAGS = [
    "intro", "outro", "interlude", "remix", "live",
    "acoustic", "instrumental", "skit", "spoken",
    "reprise", "demo",
]

# Dataset column reference (backend/data/genius_subset.csv — a filtered slice
# of the Genius Song Lyrics dataset, produced by
# backend/scripts/extract_genius_subset.py)
# artist – performing artist
# title  – track title
# tag    – Genius genre tag (pop, rock, rap, country, rb, misc, ...)
# year   – release year
# views  – Genius page view count, a rough popularity proxy
# lyrics – full raw lyric text
# language – ISO code; subset is pre-filtered to "en"


class GeniusDatasetLoader:
    """
    Loads song data from a local subset of the Genius Song Lyrics dataset.

    Unlike DatasetLoader's Spotify Million Song Dataset, this source carries
    release year (and genre / view count), which unlocks the year-over-year
    trend views in the frontend.

    Public interface mirrors DatasetLoader so it's a drop-in replacement:
      - get_song_list(artist_name, max_songs)      -> pd.DataFrame
      - get_artists_songs(artist_list, max_songs)   -> pd.DataFrame
      - list_artists()                              -> list[str]
    """

    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self._df = None

    @property
    def _data(self) -> pd.DataFrame:
        if self._df is None:
            df = pd.read_csv(self.csv_path)
            df["artist"] = df["artist"].astype(str).str.strip()
            df["title"] = df["title"].astype(str).str.strip()
            self._df = df
        return self._df

    def _is_alternate(self, title: str) -> bool:
        return any(tag in title.lower() for tag in ALTERNATE_TAGS)

    def _clean_lyrics(self, lyrics: str) -> str:
        lyrics = lyrics.replace("\r\n", "\n").replace("\r", "\n")
        return lyrics.strip()

    def _build_row(self, row: pd.Series) -> dict:
        year = int(row["year"]) if pd.notna(row.get("year")) else None
        return {
            "song_id": str(uuid.uuid5(
                uuid.NAMESPACE_DNS,
                f"{row['artist']}::{row['title']}"
            )),
            "title": row["title"],
            "album": None,
            "release_date": f"{year}-01-01" if year else None,
            "release_date_precision": "year" if year else "unknown",
            "year": year,
            "genre": row.get("tag") or None,
            "views": int(row["views"]) if pd.notna(row.get("views")) else None,
            "lyrics": self._clean_lyrics(str(row["lyrics"])),
        }

    def list_artists(self) -> list[str]:
        return sorted(self._data["artist"].unique().tolist())

    def get_song_list(self, artist_name: str, max_songs: int = 100) -> pd.DataFrame:
        artist_lower = artist_name.lower()
        matches = self._data[self._data["artist"].str.lower() == artist_lower]

        if matches.empty:
            print(f"'{artist_name}' not found in dataset.")
            return pd.DataFrame()

        seen_titles: set[str] = set()
        songs: list[dict] = []

        for _, row in matches.iterrows():
            title = row["title"]

            if not title:
                continue
            if self._is_alternate(title):
                continue
            if title.lower() in seen_titles:
                continue

            built = self._build_row(row)

            if not built["lyrics"]:
                continue

            seen_titles.add(title.lower())
            songs.append(built)

            if len(songs) >= max_songs:
                break

        print(f"Loaded {len(songs)} songs for {artist_name}.")
        return pd.DataFrame(songs)

    def get_artists_songs(
        self, artist_list: list[str], max_songs: int = 100
    ) -> pd.DataFrame:
        all_songs = []

        for artist in artist_list:
            print(f"Fetching songs for {artist}...")
            songs = self.get_song_list(artist, max_songs)
            all_songs.append(songs)

        return pd.concat(all_songs, ignore_index=True)
