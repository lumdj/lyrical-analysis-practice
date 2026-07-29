import pandas as pd
import spacy
import nltk
from collections import Counter
from nrclex import NRCLex
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.corpus import cmudict

nltk.download('cmudict', quiet=True)


class Analyzer:
    COLUMN_ORDER = [
        'song_id',
        'unique_words',
        'vocab_richness',
        'avg_line_len',
        'repetition_ratio',
        'sentiment_compound',
        'sentiment_pos',
        'sentiment_neu',
        'sentiment_neg',
        'rhyme_density',
        'emotion_anger',
        'emotion_anticipation',
        'emotion_disgust',
        'emotion_fear',
        'emotion_joy',
        'emotion_negative',
        'emotion_positive',
        'emotion_sadness',
        'emotion_surprise',
        'emotion_trust',
    ]

    METRIC_COLS = [
        "vocab_richness", "unique_words", "avg_line_len",
        "repetition_ratio", "rhyme_density", "sentiment_compound",
        "sentiment_pos", "sentiment_neu", "sentiment_neg",
        "emotion_anger", "emotion_anticipation", "emotion_disgust",
        "emotion_fear", "emotion_joy", "emotion_negative",
        "emotion_positive", "emotion_sadness", "emotion_surprise", "emotion_trust",
    ]

    def __init__(self):
        self.nlp = spacy.load('en_core_web_sm', disable=['ner', 'parser'])
        self.stopwords = spacy.lang.en.stop_words.STOP_WORDS.copy()
        self.stopwords.update({
            "oh", "yeah", "ooh", "ah", "na", "la", "woo", "hey", "ha",
            "uh", "mmm", "whoa", "yah", "ay", "sha", "doo", "dum", "bam",
            "ba", "da", "pa", "fa", "ho", "woah", "yea", "ye", "mm",
            "like", "to",
        })
        self.sent = SentimentIntensityAnalyzer()
        self.pronouncing_dict = cmudict.dict()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_song(self, song):
        lyrics = song['lyrics_analysis']
        tokens = self._preprocess(lyrics)

        analysis = {
            'song_id': str(song['song_id']),
            'unique_words': self._unique_words(tokens),
            'vocab_richness': self._vocab_richness(tokens),
            'avg_line_len': self._avg_line_len(lyrics),
            'repetition_ratio': self._repitition_ratio(tokens),
            'rhyme_density': self._rhyme_density(lyrics),
        }

        sentiment_score = self.sent.polarity_scores(lyrics)
        for key, value in sentiment_score.items():
            analysis[f'sentiment_{key}'] = value

        emotion_score = self._emotion(tokens)
        for key, value in emotion_score.items():
            analysis[f'emotion_{key}'] = value

        return pd.Series(analysis)

    def analyze_songs(self, songs):
        analyzed = songs.apply(self.analyze_song, axis=1)
        return analyzed[self.COLUMN_ORDER]

    def aggregate_by_year(self, song_results):
        """
        Aggregate song-level metrics into year-level summaries.

        Replaces aggregate_albums() — the Kaggle dataset does not include
        album info, so year is the natural time grouping instead.

        Parameters
        ----------
        song_results : list[dict] or pd.DataFrame
            Output of analyze_songs() joined with song metadata.

        Returns
        -------
        pd.DataFrame with columns: [year, song_count, <metric_cols>]
        """
        df = pd.DataFrame(song_results)

        if 'year' not in df.columns or df['year'].isna().all():
            print("Warning: no year data available, skipping year aggregation.")
            return pd.DataFrame()

        df['year'] = pd.to_numeric(df['year'], errors='coerce')
        df = df.dropna(subset=['year'])
        df['year'] = df['year'].astype(int)

        agg_funcs = {col: 'mean' for col in self.METRIC_COLS if col in df.columns}
        agg_funcs['song_id'] = 'count'  # track how many songs per year

        year_summary = (
            df.groupby('year')
            .agg(agg_funcs)
            .rename(columns={'song_id': 'song_count'})
            .reset_index()
            .sort_values('year')
        )

        available_metrics = [c for c in self.METRIC_COLS if c in year_summary.columns]
        return year_summary[['year', 'song_count'] + available_metrics]

    def aggregate_artists(self, song_results, artist_name="Unknown"):
        """
        Aggregate song-level metrics directly into a single artist-level summary.

        Averages across songs (not years) so this works whether or not the
        source dataset carries release years — some datasets (e.g. the
        Spotify Million Song Dataset) have no time dimension at all, and
        deriving the artist summary from year_summary would silently
        produce an empty/all-NaN row in that case.

        Parameters
        ----------
        song_results : list[dict] or pd.DataFrame
            Output of analyze_songs() joined with song metadata (i.e. the
            "analyzed" stage), one row per song.
        artist_name : str

        Returns
        -------
        Single-row pd.DataFrame with artist-level averages.
        """
        df = pd.DataFrame(song_results)

        available_metrics = [c for c in self.METRIC_COLS if c in df.columns]
        summary = df[available_metrics].mean().round(3).to_dict()

        if 'year' in df.columns:
            year_col = pd.to_numeric(df['year'], errors='coerce').dropna()
        else:
            year_col = pd.Series(dtype=float)

        summary.update({
            "artist": artist_name,
            "num_songs": len(df),
            "earliest_year": int(year_col.min()) if not year_col.empty else None,
            "latest_year": int(year_col.max()) if not year_col.empty else None,
        })

        return pd.DataFrame([summary])

    def word_frequencies(self, song, n=20):
        tokens = self._preprocess(song['lyrics_analysis'])
        counter = Counter(tokens)
        freqs = counter.most_common(n)
        return pd.DataFrame(freqs, columns=['word', 'count'])

    # ------------------------------------------------------------------
    # Private helpers (unchanged from original)
    # ------------------------------------------------------------------

    def _preprocess(self, lyrics):
        tokens = self.nlp(lyrics)
        cleaned = []
        for token in tokens:
            if token.text.isalpha() and token.text.lower() not in self.stopwords:
                cleaned.append(token.lemma_.lower())
        return cleaned

    def _unique_words(self, tokens):
        return len(set(tokens))

    def _vocab_richness(self, tokens):
        return round(len(set(tokens)) / len(tokens), 3) if tokens else 0

    def _avg_line_len(self, lyrics):
        lines = lyrics.splitlines()
        if not lines:
            return 0
        return round(sum(len(line.split()) for line in lines) / len(lines), 3)

    def _repitition_ratio(self, tokens):
        if not tokens:
            return 0
        return round(1 - (len(set(tokens)) / len(tokens)), 3)

    def _rhyme_density(self, lyrics):
        lines = [line.strip().split() for line in lyrics.splitlines() if line.strip()]
        last_words = [line[-1].lower() for line in lines if line]

        endings = []
        for word in last_words:
            if word in self.pronouncing_dict:
                pronunciation = self.pronouncing_dict[word][0]
                rhyme_part = self._get_rhyme_part(pronunciation)
                if rhyme_part:
                    endings.append((word, rhyme_part))

        if len(endings) < 2:
            return 0.0

        rhymes = 0
        total_pairs = 0
        for i in range(len(endings)):
            for j in range(i + 1, len(endings)):
                total_pairs += 1
                if endings[i][1] == endings[j][1]:
                    rhymes += 1

        return round(rhymes / total_pairs, 3) if total_pairs > 0 else 0.0

    def _get_rhyme_part(self, pronunciation):
        vowels = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
        for i in range(len(pronunciation) - 1, -1, -1):
            if pronunciation[i][:2] in vowels:
                return tuple(pronunciation[i:])
        return None

    def _emotion(self, tokens):
        emotion_categories = [
            'anger', 'anticipation', 'disgust', 'fear', 'joy',
            'negative', 'positive', 'sadness', 'surprise', 'trust',
        ]
        emotion_scores = {cat: 0 for cat in emotion_categories}
        text_object = NRCLex()
        text_object.load_token_list(tokens)

        for key, value in text_object.raw_emotion_scores.items():
            if key in emotion_scores:
                emotion_scores[key] = value

        return emotion_scores