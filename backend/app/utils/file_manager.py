import os
import pandas as pd
from datetime import datetime


class FileManager:
    STAGE_KEYS = {
        "raw": "song_id",
        "clean": "song_id",
        "analyzed": "song_id",
        "year_summary": "year",   # was "album_summary": "album"
        "artist_summary": None,
    }

    # Stages that live under analyzed/{artist}/ rather than their own top-level dir
    SUMMARY_STAGES = {"year_summary", "artist_summary"}

    def __init__(self, base_dir='backend/data', enable_backups=True):
        self.base_dir = base_dir
        self.stage_dirs = {
            'raw': os.path.join(base_dir, 'raw'),
            'clean': os.path.join(base_dir, 'clean'),
            'analyzed': os.path.join(base_dir, 'analyzed'),
        }
        self.enable_backups = enable_backups
        self._ensure_dirs()

    def _ensure_dirs(self):
        for directory in self.stage_dirs.values():
            os.makedirs(directory, exist_ok=True)

    # ------------------------------------------------------------------
    # Public save / load
    # ------------------------------------------------------------------

    def save_csv(self, artist_name, data, stage):
        if stage not in self.STAGE_KEYS:
            raise ValueError(f"Unknown stage: {stage}")

        format_artist = artist_name.replace(' ', '_').lower()

        if stage in self.SUMMARY_STAGES:
            directory = os.path.join(self.stage_dirs['analyzed'], format_artist)
        else:
            directory = os.path.join(self.stage_dirs[stage], format_artist)

        os.makedirs(directory, exist_ok=True)
        return self._save_csv(data, directory, artist_name, stage)

    def load_csv(self, artist_name, stage):
        if stage not in self.STAGE_KEYS:
            raise ValueError(f"Unknown stage: {stage}")

        format_artist = artist_name.replace(' ', '_').lower()

        if stage in self.SUMMARY_STAGES:
            artist_dir = os.path.join(self.stage_dirs['analyzed'], format_artist)
        else:
            artist_dir = os.path.join(self.stage_dirs[stage], format_artist)

        filename = f'{format_artist}_{stage}.csv'
        filepath = os.path.join(artist_dir, filename)

        if not os.path.exists(filepath):
            print(f'No {stage} file found for {artist_name}')
            return pd.DataFrame()

        df = pd.read_csv(filepath)
        print(f"Loaded {len(df)} {stage} entries for {artist_name}.")
        return df

    # ------------------------------------------------------------------
    # Convenience loaders
    # ------------------------------------------------------------------

    def load_year_summary(self, artist_name):
        """Load year-level aggregated metrics for an artist."""
        return self._load_summary(artist_name, 'year_summary')

    def load_artist_summary(self, artist_name):
        return self._load_summary(artist_name, 'artist_summary')

    def load_all_artist_summaries(self):
        """
        Walk through artist directories and load all *_artist_summary.csv files.
        Returns one concatenated DataFrame.
        """
        all_dfs = []

        for artist_dir in os.listdir(self.stage_dirs['analyzed']):
            path = os.path.join(
                self.stage_dirs['analyzed'], artist_dir,
                f"{artist_dir}_artist_summary.csv"
            )
            if os.path.exists(path):
                try:
                    df = pd.read_csv(path)
                    all_dfs.append(df)
                except Exception as e:
                    print(f"Skipping {path}: {e}")

        if not all_dfs:
            raise FileNotFoundError("No artist summary CSVs found in processed directory.")

        return pd.concat(all_dfs, ignore_index=True)

    # ------------------------------------------------------------------
    # On-the-fly summarization helpers
    # ------------------------------------------------------------------

    def summarize_by_year(self, artist_name):
        """
        Merge raw + analyzed CSVs and return year-level metric averages.
        Replaces summarize_by_album() — album is not available in the dataset.
        """
        merged = self._merge_raw_analyzed(artist_name)
        if merged.empty:
            return pd.DataFrame()

        if 'year' not in merged.columns:
            print(f"No 'year' column available for {artist_name}.")
            return pd.DataFrame()

        exclude_cols = {"song_id", "artist_name", "year"}
        numeric_cols = [
            col for col in merged.select_dtypes(include="number").columns
            if col not in exclude_cols
        ]

        summary = merged.groupby('year')[numeric_cols].mean().round(3).reset_index()
        return summary

    def summarize_by_artist(self, artist_name):
        merged = self._merge_raw_analyzed(artist_name)
        if merged.empty:
            return pd.DataFrame()

        exclude_cols = {"song_id", "artist_name", "year", "release_date"}
        numeric_cols = [
            col for col in merged.select_dtypes(include="number").columns
            if col not in exclude_cols
        ]

        summary = merged[numeric_cols].mean().round(3).to_frame().T
        summary.insert(0, "artist_name", artist_name)
        return summary

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_summary(self, artist_name, stage):
        format_artist = artist_name.replace(' ', '_').lower()
        artist_dir = os.path.join(self.stage_dirs['analyzed'], format_artist)
        filename = f'{format_artist}_{stage}.csv'
        filepath = os.path.join(artist_dir, filename)

        if not os.path.exists(filepath):
            print(f'No {stage} file found for {artist_name}')
            return pd.DataFrame()

        df = pd.read_csv(filepath)
        print(f"Loaded {stage} for {artist_name} with {len(df)} rows.")
        return df

    def _save_csv(self, data, directory, artist_name, stage):
        if data.empty:
            print(f'No {stage} data to save.')
            return None

        df_new = pd.DataFrame(data)
        format_artist = artist_name.replace(' ', '_').lower()
        filename = f'{format_artist}_{stage}.csv'
        filepath = os.path.join(directory, filename)

        unique_key = self.STAGE_KEYS.get(stage)

        if os.path.exists(filepath) and unique_key:
            df_old = pd.read_csv(filepath)
            old_ids = set(df_old[unique_key].astype(str).unique())
            new_df_filtered = df_new[~df_new[unique_key].astype(str).isin(old_ids)]

            if new_df_filtered.empty:
                print(f'No new {stage} data for {artist_name}. File not updated.')
                return filepath

            if self.enable_backups:
                self._backup(filepath, directory, format_artist, stage)

            updated_df = pd.concat([df_old, new_df_filtered], ignore_index=True)
            updated_df.to_csv(filepath, index=False, encoding='utf-8')
            print(f'Updated {artist_name} {stage} file with {len(new_df_filtered)} entries')

        else:
            if os.path.exists(filepath) and self.enable_backups:
                self._backup(filepath, directory, format_artist, stage)

            df_new.to_csv(filepath, index=False, encoding='utf-8')
            print(f'Saved {artist_name} {stage} file with {len(df_new)} entries')

        return filepath

    def _backup(self, filepath, directory, format_artist, stage):
        backup_dir = os.path.join(directory, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'{format_artist}_{stage}_{timestamp}.csv'
        backup_filepath = os.path.join(backup_dir, backup_filename)
        os.rename(filepath, backup_filepath)
        print(f'Backup saved: {backup_filepath}')

    def _merge_raw_analyzed(self, artist_name):
        """
        Join analyzed metrics back to raw metadata for on-the-fly summarization.
        Pulls 'year' instead of 'album' since the dataset does not include album info.
        """
        raw_df = self.load_csv(artist_name, "raw")
        analyzed_df = self.load_csv(artist_name, "analyzed")

        if raw_df.empty or analyzed_df.empty:
            print(f"Missing raw or analyzed data for {artist_name}.")
            return pd.DataFrame()

        # Carry over whichever metadata columns are available
        meta_cols = ['song_id', 'release_date']
        if 'year' in raw_df.columns:
            meta_cols.append('year')

        merged = pd.merge(analyzed_df, raw_df[meta_cols], on='song_id', how='left')
        print(f"Merged {len(merged)} records for {artist_name}.")
        return merged