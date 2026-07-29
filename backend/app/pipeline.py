import pandas as pd
from backend.app.services.genius_dataset_loader import GeniusDatasetLoader
from backend.app.services.cleaner import Cleaner
from backend.app.services.analyzer import Analyzer
from backend.app.utils.file_manager import FileManager

DATASET_PATH = "backend/data/genius_subset.csv"

loader = GeniusDatasetLoader(csv_path=DATASET_PATH)
cleaner = Cleaner()
analyzer = Analyzer()
fm = FileManager()


def run(artists):
    for artist in artists:
        print(f"\n=== Processing {artist} ===")

        # STEP 1: Load from dataset
        raw_songs = loader.get_song_list(artist)
        if raw_songs.empty:
            print(f"No songs found for {artist}, skipping.")
            continue
        fm.save_csv(artist, raw_songs, "raw")
        print(f"Saved raw songs for {artist}")

        # STEP 2: Clean
        cleaned = cleaner.clean_songs(raw_songs)
        fm.save_csv(artist, cleaned, "clean")
        print(f"Saved cleaned songs for {artist}")

        # STEP 3: Analyze (song-level)
        analyzed = analyzer.analyze_songs(cleaned)

        # song_id is already in analyzed — don't include it in meta_cols or it duplicates
        meta_cols = ["title", "release_date"]
        if "year" in cleaned.columns:
            meta_cols.append("year")

        analyzed = pd.concat(
            [cleaned[meta_cols].reset_index(drop=True), analyzed.reset_index(drop=True)],
            axis=1
        )
        fm.save_csv(artist, analyzed, "analyzed")
        print(f"Saved song summaries for {artist}")

        # STEP 4: Aggregate by year (only produced when the dataset carries
        # release years — the Spotify Million Song Dataset does not, so
        # this is skipped for it and no year_summary file is written)
        year_summary = analyzer.aggregate_by_year(analyzed.to_dict(orient="records"))
        if not year_summary.empty:
            fm.save_csv(artist, year_summary, "year_summary")
            print(f"Saved year summaries for {artist}")

        # STEP 5: Aggregate artist directly from song-level metrics, so this
        # doesn't depend on year_summary existing
        artist_summary = analyzer.aggregate_artists(analyzed.to_dict(orient="records"), artist)
        fm.save_csv(artist, artist_summary, "artist_summary")
        print(f"Saved artist summary for {artist}")


if __name__ == "__main__":
    # Chosen for song-count and genre/era diversity within the dataset
    # (verified present via DatasetLoader.list_artists()).
    artists = [
        "Taylor Swift", "The Weeknd", "Bon Jovi",
        "Johnny Cash", "Cher", "Donna Summer",
    ]

    run(artists)