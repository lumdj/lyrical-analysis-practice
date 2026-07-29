import pandas as pd


class MetricsNormalizer:
    VALID_LEVELS = {"year", "artist"}

    def __init__(self, level="year"):
        """
        Generic normalizer for artist or year summaries.

        level: "year" or "artist"
            "year"   — normalizes rows from aggregate_by_year() output,
                       identified by the integer 'year' column.
            "artist" — normalizes rows from artist summary output,
                       identified by the string 'artist' column.

        Note: "album" level has been removed since the Kaggle dataset
        does not include album information.
        """
        if level not in self.VALID_LEVELS:
            raise ValueError(f"level must be one of: {self.VALID_LEVELS}")

        self.level = level
        self.id_col = level  # "year" or "artist"

        # Base radar metrics — unchanged
        self.metrics = [
            "sentiment_compound",
            "vocab_richness",
            "repetition_ratio",
            "rhyme_density",
            "avg_line_len",
        ]

    def _normalize_df(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize metrics using percentile/quantile scaling (0–1)."""
        metrics = self.metrics.copy()
        metrics += [c for c in df.columns if c.startswith("emotion_")]

        norm_df = df.copy()
        for col in metrics:
            if col in df.columns:
                series = df[col].astype(float)

                # Special case: sentiment [-1, 1] → [0, 1]
                if col == "sentiment_compound":
                    series = (series + 1) / 2

                norm_df[f"norm_{col}"] = series.rank(pct=True)

        return norm_df

    def get(self, df: pd.DataFrame, item: int | str) -> dict:
        """
        Return normalized metrics for a single year or artist.

        Parameters
        ----------
        df   : DataFrame from aggregate_by_year() or artist summaries.
        item : int year (e.g. 2019) or str artist name (e.g. "SZA").
        """
        norm_df = self._normalize_df(df)

        if self.level == "year":
            # year column is numeric — compare as int, no string ops
            try:
                item_int = int(item)
            except (ValueError, TypeError):
                raise ValueError(f"Expected an integer year, got: {item!r}")

            subset = norm_df[norm_df[self.id_col] == item_int]
        else:
            # artist column is a string — case-insensitive match
            subset = norm_df[norm_df[self.id_col].astype(str).str.lower() == str(item).lower()]

            if subset.empty:
                # fallback: partial match
                subset = norm_df[norm_df[self.id_col].astype(str).str.contains(str(item), case=False)]

        if subset.empty:
            raise ValueError(f"{self.level.title()} '{item}' not found.")

        row = subset.iloc[0]

        normalized = {}
        for col in self.metrics:
            norm_key = f"norm_{col}"
            if norm_key in row.index:
                # Rename sentiment_compound → sentiment for cleaner API output
                out_key = "sentiment" if col == "sentiment_compound" else col
                normalized[out_key] = row[norm_key]

        for c in df.columns:
            if c.startswith("emotion_") and f"norm_{c}" in row.index:
                normalized[c] = row[f"norm_{c}"]

        return {self.id_col: row[self.id_col], "normalized": normalized}