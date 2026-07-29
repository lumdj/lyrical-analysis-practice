# Lyrical Analysis Dashboard

A full-stack app for exploring lyrical metrics — vocabulary richness,
sentiment, rhyme density, repetition, emotion breakdown — across an
artist's discography. Includes year-over-year trend views, standout-track
highlights, and an "Artist Battle" comparison game.

## Features

- **Artist explorer** — radar chart of overall lyrical metrics per artist,
  with word cloud and emotion breakdown on drill-in
- **Year-over-year trends** — vocabulary/sentiment and emotion trend lines
  across an artist's career, plus per-year drill-down
- **Standout tracks** — most vocabulary-rich, happiest/saddest, most
  rhyme-dense, most repetitive, and longest-lined song per artist
- **Population baseline** — each artist's radar overlays a 50th-percentile
  reference line computed against the other artists in the dataset
- **Artist Battle** — guess which of two artists scores higher on a given
  metric, including a version pinned to whichever artist you were just
  viewing

## Tech stack

- **Frontend** — React 18 (Create React App), Tailwind CSS, Recharts,
  lucide-react — see [frontend/](frontend/)
- **Backend** — FastAPI, pandas, spaCy, NLTK (VADER sentiment + cmudict
  rhyme detection), NRCLex (emotion lexicon) — see [backend/](backend/)

## Data

Lyrics and metadata for 6 artists (Taylor Swift, The Weeknd, Bon Jovi,
Johnny Cash, Cher, Donna Summer) are a filtered slice of the
[Genius Song Lyrics dataset](https://www.kaggle.com/datasets/carlosgdcj/genius-song-lyrics-with-language-information),
extracted via [backend/scripts/extract_genius_subset.py](backend/scripts/extract_genius_subset.py).
That script needs a local copy of the full ~9GB source CSV to run — it's
not part of this repo, only the resulting per-artist subset
(`backend/data/genius_subset.csv`, ~4MB) is checked in.

The analysis pipeline ([backend/app/pipeline.py](backend/app/pipeline.py))
turns that subset into the per-artist `raw` → `clean` → `analyzed` →
`year_summary`/`artist_summary` CSVs the API serves from
(`backend/data/`). Re-run it with:

```bash
python -m backend.app.pipeline
```

## Running locally

### Backend

From the repo root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

Serves the API at `http://localhost:8000` (`/docs` for interactive
OpenAPI docs). The spaCy English model and NLTK's `cmudict` corpus are
either bundled in `requirements.txt` or downloaded automatically on first
run.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm start
```

Serves the app at `http://localhost:3000`. It expects the API at
`http://localhost:8000/api` by default — override with a
`REACT_APP_API_URL` env var in `frontend/.env` if needed.

### Tests

```bash
pytest backend/tests
```

## Project structure

```
backend/
  app/
    routes/       API route handlers
    services/      dataset loading, cleaning, and analysis logic
    utils/         file I/O and metrics normalization helpers
    pipeline.py    orchestrates the raw -> clean -> analyzed pipeline
  data/            per-artist CSVs at each pipeline stage (small, checked in)
  scripts/         one-off data extraction scripts
  tests/           pytest suite
frontend/
  src/
    components/    views, cards, charts, and the battle game
    hooks/         one data-fetching hook per API resource
    services/      API client
```
