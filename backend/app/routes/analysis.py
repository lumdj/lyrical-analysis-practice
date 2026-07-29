from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import random
from backend.app.utils.metrics_normalizer import MetricsNormalizer
from backend.app.services.analyzer import Analyzer
from backend.app.utils.word_frequency_helper import WordFrequencyHelper
from backend.app.utils.file_manager import FileManager

router = APIRouter(tags=["analysis"])

fm = FileManager()
analyzer = Analyzer()
wf = WordFrequencyHelper(analyzer)


# ==================== HELPER FUNCTIONS ====================

def extract_emotions_from_normalized(normalized_metrics: dict) -> dict:
    """Extract emotion scores from normalized metrics."""
    emotions = {}
    emotion_mapping = {
        'emotion_joy': 'joy',
        'emotion_sadness': 'sadness',
        'emotion_anger': 'anger',
        'emotion_fear': 'fear',
        'emotion_surprise': 'surprise'
    }

    for key, emotion_name in emotion_mapping.items():
        if key in normalized_metrics:
            emotions[emotion_name] = float(normalized_metrics[key])

    if not emotions:
        emotions = {
            "joy": 0.0,
            "sadness": 0.0,
            "anger": 0.0,
            "fear": 0.0,
            "surprise": 0.0
        }

    return emotions


def format_metrics_for_frontend(normalized_metrics: dict, raw_row) -> dict:
    """Convert normalized metrics + a raw summary row to frontend format."""
    emotion_values = [v for k, v in normalized_metrics.items() if k.startswith('emotion_')]
    emotion_score = sum(emotion_values) / len(emotion_values) if emotion_values else 0.5

    return {
        "vocabularyRichness": float(normalized_metrics.get('vocab_richness', 0)),
        "uniqueWordCount": int(raw_row.get('unique_words', 0) or 0),
        "sentimentScore": float(normalized_metrics.get('sentiment', 0)),
        "emotionScore": float(emotion_score),
        "avgLineLength": float(normalized_metrics.get('avg_line_len', 0)),
        "rhymeDensity": float(normalized_metrics.get('rhyme_density', 0)),
        "repetitionRatio": float(normalized_metrics.get('repetition_ratio', 0))
    }


# ==================== ARTISTS ENDPOINTS ====================

@router.get("/artists")
def get_all_artists(search: Optional[str] = Query(None)):
    """Get all artists, optionally filtered by search query."""
    try:
        artist_df = fm.load_all_artist_summaries()

        if search:
            artist_df = artist_df[artist_df['artist'].str.contains(search, case=False, na=False)]

        result = []
        for _, row in artist_df.iterrows():
            result.append({
                "id": hash(row['artist']) % 1000000,
                "name": row['artist'],
                "songCount": int(row.get('num_songs', 0) or 0),
            })

        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=f"Data not found: {str(e)}")


@router.get("/artists/{artist_name}")
def get_artist_detail(artist_name: str):
    """Get single artist details."""
    try:
        artist_df = fm.load_all_artist_summaries()
        match = artist_df[artist_df['artist'].str.lower() == artist_name.lower()]

        if match.empty:
            raise HTTPException(status_code=404, detail=f"Artist '{artist_name}' not found")

        row = match.iloc[0]
        return {
            "id": hash(row['artist']) % 1000000,
            "name": row['artist'],
            "songCount": int(row.get('num_songs', 0) or 0),
            "earliestYear": int(row['earliest_year']) if row.get('earliest_year') == row.get('earliest_year') and row.get('earliest_year') is not None else None,
            "latestYear": int(row['latest_year']) if row.get('latest_year') == row.get('latest_year') and row.get('latest_year') is not None else None,
        }
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/artists/{artist_name}/metrics")
def get_artist_metrics_aggregated(artist_name: str):
    """Get averaged metrics across all of an artist's songs."""
    try:
        artist_df = fm.load_all_artist_summaries()

        normalizer = MetricsNormalizer(level="artist")
        metrics = normalizer.get(artist_df, artist_name)
        normalized = metrics["normalized"]

        artist_row = artist_df[artist_df['artist'].str.lower() == artist_name.lower()].iloc[0]

        return format_metrics_for_frontend(normalized, artist_row)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/artists/{artist_name}/words")
def get_artist_words(artist_name: str, n_words: int = 15):
    """Get top words used by artist (aggregated across all songs)."""
    try:
        clean_df = fm.load_csv(artist_name, stage="clean")
        if clean_df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for artist '{artist_name}'")

        words = wf.artist_frequencies(clean_df, n=n_words)
        return [{"word": w["word"], "count": int(w["count"])} for w in words]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Data not found for artist '{artist_name}': {e}")


@router.get("/artists/{artist_name}/songs/highlights")
def get_artist_song_highlights(artist_name: str):
    """Standout individual songs for an artist, pulled from the full catalog (not year-scoped)."""
    analyzed_df = fm.load_csv(artist_name, stage="analyzed")
    if analyzed_df.empty:
        raise HTTPException(status_code=404, detail=f"No data found for artist '{artist_name}'")

    def pick(column: str, mode: str, label: str):
        col = analyzed_df[column].dropna()
        if col.empty:
            return None
        idx = col.idxmax() if mode == "max" else col.idxmin()
        row = analyzed_df.loc[idx]
        raw_value = float(row[column])
        value = (raw_value + 1) / 2 if column == "sentiment_compound" else raw_value
        return {
            "label": label,
            "title": row["title"],
            "value": round(value, 3),
        }

    highlights = [
        pick("vocab_richness", "max", "Most Vocabulary-Rich"),
        pick("sentiment_compound", "max", "Happiest Track"),
        pick("sentiment_compound", "min", "Saddest Track"),
        pick("rhyme_density", "max", "Highest Rhyme Density"),
        pick("repetition_ratio", "max", "Most Repetitive"),
        pick("avg_line_len", "max", "Longest Lines"),
    ]

    return [h for h in highlights if h is not None]


@router.get("/artists/{artist_name}/emotions")
def get_artist_emotions(artist_name: str):
    """Get emotion breakdown for artist (aggregated/averaged)."""
    try:
        artist_df = fm.load_all_artist_summaries()

        normalizer = MetricsNormalizer(level="artist")
        metrics = normalizer.get(artist_df, artist_name)
        normalized = metrics["normalized"]

        return extract_emotions_from_normalized(normalized)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==================== YEARS ENDPOINTS ====================
# Year is the available time grouping for this dataset's source data —
# some datasets (e.g. the Spotify Million Song Dataset) carry no release
# year at all, in which case these return an empty list rather than 404,
# since "no time dimension available" isn't an error.

@router.get("/artists/{artist_name}/years")
def get_artist_years(artist_name: str):
    """Get all year-level summaries (with metrics) for an artist, if the dataset has years."""
    year_df = fm.load_year_summary(artist_name)

    if year_df.empty:
        return []

    normalizer = MetricsNormalizer(level="year")
    years = []

    for _, row in year_df.iterrows():
        try:
            metrics = normalizer.get(year_df, row['year'])
            formatted_metrics = format_metrics_for_frontend(metrics["normalized"], row)
        except Exception as e:
            print(f"Error normalizing year {row['year']} for {artist_name}: {e}")
            formatted_metrics = {
                "vocabularyRichness": 0.5, "uniqueWordCount": 0, "sentimentScore": 0.5,
                "emotionScore": 0.5, "avgLineLength": 0.5, "rhymeDensity": 0.5, "repetitionRatio": 0.5,
            }

        years.append({
            "id": hash(f"{artist_name}_{row['year']}") % 1000000,
            "year": int(row['year']),
            "songCount": int(row.get('song_count', 0) or 0),
            "metrics": formatted_metrics,
            "emotions": extract_emotions_from_normalized(metrics["normalized"]),
        })

    return years


@router.get("/artists/{artist_name}/years/{year}/metrics")
def get_year_metrics(artist_name: str, year: int):
    """Get year-level metrics for an artist."""
    year_df = fm.load_year_summary(artist_name)
    if year_df.empty:
        raise HTTPException(status_code=404, detail=f"No year data available for '{artist_name}'")

    try:
        normalizer = MetricsNormalizer(level="year")
        metrics = normalizer.get(year_df, year)
        normalized = metrics["normalized"]

        year_row = year_df[year_df['year'] == year].iloc[0]
        return format_metrics_for_frontend(normalized, year_row)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/artists/{artist_name}/years/{year}/words")
def get_year_words(artist_name: str, year: int, n_words: int = 15):
    """Get top words used by an artist in a given year."""
    clean_df = fm.load_csv(artist_name, stage="clean")
    if clean_df.empty:
        raise HTTPException(status_code=404, detail=f"No data found for artist '{artist_name}'")

    words = wf.year_frequencies(clean_df, year, n=n_words)
    if not words:
        raise HTTPException(status_code=404, detail=f"No songs found for '{artist_name}' in {year}")

    return [{"word": w["word"], "count": int(w["count"])} for w in words]


@router.get("/artists/{artist_name}/years/{year}/emotions")
def get_year_emotions(artist_name: str, year: int):
    """Get emotion breakdown for an artist in a given year."""
    year_df = fm.load_year_summary(artist_name)
    if year_df.empty:
        raise HTTPException(status_code=404, detail=f"No year data available for '{artist_name}'")

    try:
        normalizer = MetricsNormalizer(level="year")
        metrics = normalizer.get(year_df, year)
        return extract_emotions_from_normalized(metrics["normalized"])
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/artists/{artist_name}/years/{year}/songs")
def get_year_songs(artist_name: str, year: int):
    """Get individual song metrics for an artist's songs released in a given year."""
    analyzed_df = fm.load_csv(artist_name, stage="analyzed")
    if analyzed_df.empty or "year" not in analyzed_df.columns:
        raise HTTPException(status_code=404, detail=f"No year data available for '{artist_name}'")

    year_songs = analyzed_df[analyzed_df["year"] == year]
    if year_songs.empty:
        raise HTTPException(status_code=404, detail=f"No songs found for '{artist_name}' in {year}")

    songs = []
    for _, row in year_songs.iterrows():
        sentiment = row.get("sentiment_compound", 0) or 0
        songs.append({
            "id": hash(f"{artist_name}_{year}_{row['title']}") % 1000000,
            "name": row["title"],
            "vocabularyRichness": float(row.get("vocab_richness", 0) or 0),
            "sentimentScore": float((sentiment + 1) / 2),
        })

    return songs


# ==================== GAME ENDPOINTS ====================

@router.get("/game/random-pair")
def get_random_artist_pair(artist: Optional[str] = Query(None)):
    """Get two artists for the battle game. If `artist` is given, it's pinned as artist1
    and paired against a random opponent; otherwise both are chosen at random."""
    try:
        artist_df = fm.load_all_artist_summaries()
        artists = artist_df['artist'].unique().tolist()

        if len(artists) < 2:
            raise HTTPException(status_code=400, detail="Not enough artists for game")

        if artist:
            matches = [a for a in artists if a.lower() == artist.lower()]
            if not matches:
                raise HTTPException(status_code=404, detail=f"Artist '{artist}' not found")
            pinned = matches[0]
            opponent = random.choice([a for a in artists if a != pinned])
            selected = [pinned, opponent]
        else:
            selected = random.sample(artists, 2)

        normalizer = MetricsNormalizer(level="artist")

        result = {"artist1": None, "artist2": None}

        for idx, artist_name in enumerate(selected):
            key = f"artist{idx + 1}"

            metrics = normalizer.get(artist_df, artist_name)
            normalized = metrics["normalized"]
            artist_row = artist_df[artist_df['artist'].str.lower() == artist_name.lower()].iloc[0]

            result[key] = {
                "id": hash(artist_name) % 1000000,
                "name": artist_name,
                "songCount": int(artist_row.get('num_songs', 0) or 0),
                "metrics": format_metrics_for_frontend(normalized, artist_row)
            }

        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
