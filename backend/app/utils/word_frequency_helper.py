import pandas as pd
from collections import Counter


class WordFrequencyHelper:
    def __init__(self, analyzer):
        """
        analyzer: instance of Analyzer (requires _preprocess + word_frequencies methods).
        """
        self.analyzer = analyzer

    def artist_frequencies(self, df: pd.DataFrame, n: int = 20) -> list[dict]:
        """
        Top-N word frequencies across all songs for a single artist.
        Unchanged — operates on lyrics_analysis which is always present.
        """
        lyrics = " ".join(df['lyrics_analysis'].dropna().astype(str).tolist())
        freqs = self.analyzer.word_frequencies({"lyrics_analysis": lyrics}, n=n)
        return freqs.to_dict(orient="records")

    def year_frequencies(self, df: pd.DataFrame, year: int, n: int = 20) -> list[dict]:
        """
        Top-N word frequencies for songs released in a given year.

        Replaces album_frequencies() — the Kaggle dataset does not include
        album info, so year is the available grouping dimension.

        Parameters
        ----------
        df   : cleaned songs DataFrame (must have 'year' and 'lyrics_analysis').
        year : integer release year to filter on (e.g. 2017).
        n    : number of top words to return.
        """
        if 'year' not in df.columns:
            print("'year' column not found in DataFrame.")
            return []

        subset = df[df['year'] == int(year)]
        if subset.empty:
            print(f"No songs found for year {year}.")
            return []

        lyrics = " ".join(subset['lyrics_analysis'].dropna().astype(str).tolist())
        freqs = self.analyzer.word_frequencies({"lyrics_analysis": lyrics}, n=n)
        return freqs.to_dict(orient="records")