"""
One-off extraction: pull rows for a fixed set of artists out of the full
Genius Song Lyrics dataset (title,tag,artist,year,views,features,lyrics,id,
language_cld3,language_ft,language — ~5.3M rows / ~9GB) and write a small
per-artist subset that GeniusDatasetLoader can read directly.

The full source CSV is never committed to the repo (see README for where to
download it); this script just needs to be pointed at a local copy again if
the subset ever needs to be regenerated or extended to more artists.

Usage: python -m backend.scripts.extract_genius_subset
"""
import pandas as pd

SOURCE_PATH = "backend/data/song_lyrics.csv"
OUTPUT_PATH = "backend/data/genius_subset.csv"
CHUNK_SIZE = 200_000

TARGET_ARTISTS = [
    "Taylor Swift", "The Weeknd", "Bon Jovi",
    "Johnny Cash", "Cher", "Donna Summer",
]
TARGET_ARTISTS_LOWER = {a.lower() for a in TARGET_ARTISTS}

USE_COLS = ["title", "tag", "artist", "year", "views", "lyrics", "language"]


def run():
    matches = []
    rows_scanned = 0

    reader = pd.read_csv(
        SOURCE_PATH,
        usecols=USE_COLS,
        chunksize=CHUNK_SIZE,
        engine="c",
    )

    for i, chunk in enumerate(reader):
        rows_scanned += len(chunk)

        chunk = chunk[chunk["artist"].str.lower().isin(TARGET_ARTISTS_LOWER)]
        chunk = chunk[chunk["language"] == "en"]
        chunk = chunk[chunk["lyrics"].notna() & (chunk["lyrics"].str.len() > 0)]

        if not chunk.empty:
            matches.append(chunk)

        if i % 10 == 0:
            found = sum(len(m) for m in matches)
            print(f"...scanned {rows_scanned:,} rows, {found:,} matches so far")

    result = pd.concat(matches, ignore_index=True) if matches else pd.DataFrame(columns=USE_COLS)
    result = result.drop_duplicates(subset=["artist", "title"])

    result.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

    print(f"\nDone. Scanned {rows_scanned:,} rows total.")
    print(f"Wrote {len(result):,} rows to {OUTPUT_PATH}")
    print(result["artist"].value_counts())


if __name__ == "__main__":
    run()
