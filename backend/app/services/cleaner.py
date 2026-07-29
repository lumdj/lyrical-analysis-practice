import re
import pandas as pd


class Cleaner:
    def __init__(self):
        pass

    def clean(self, lyrics, mode='analysis'):
        assert mode in ['analysis', 'bot']

        # Trim any preamble before the first real section header
        match = re.search(r'\[(Verse|Intro|Chorus|Bridge|Refrain|Hook|Outro).*?\]', lyrics, re.IGNORECASE)
        if match:
            lyrics = lyrics[match.start():]

        cleaned = self._normalize_section_headers(lyrics)
        cleaned = self._remove_non_lyric_parentheticals(cleaned)
        cleaned = self._merge_parentheticals(cleaned)

        if mode == 'analysis':
            cleaned = self._remove_section_headers(cleaned)
            cleaned = self._remove_all_parentheticals(cleaned)
            cleaned = cleaned.lower()

        cleaned = self._normalize_whitespace(cleaned)
        return cleaned

    def clean_songs(self, songs):
        """
        Produce analysis and bot lyric columns from the raw lyrics.

        Output columns reflect what's actually available from the dataset:
        album is excluded since the Kaggle dataset does not include it.
        year is carried through instead for time-based aggregation downstream.
        """
        songs_copy = songs.copy()

        songs_copy['lyrics_analysis'] = songs_copy['lyrics'].apply(
            lambda x: self.clean(str(x), mode='analysis')
        )
        songs_copy['lyrics_bot'] = songs_copy['lyrics'].apply(
            lambda x: self.clean(str(x), mode='bot')
        )

        # year may not be present in all DataFrames (e.g. old scraper output),
        # so include it only when available
        base_cols = ['song_id', 'title', 'release_date', 'lyrics_analysis', 'lyrics_bot']
        if 'year' in songs_copy.columns:
            base_cols = ['song_id', 'title', 'release_date', 'year', 'lyrics_analysis', 'lyrics_bot']

        return songs_copy[base_cols]

    def clean_artists_songs(self, artists_songs):
        """
        artists_songs: dict of {artist_name: songs_df}
        """
        cleaned_data = []

        for artist, songs in artists_songs.items():
            print(f'Cleaning songs for {artist}')
            cleaned = self.clean_songs(songs)
            cleaned_data.append(cleaned)

        return pd.concat(cleaned_data, ignore_index=True)

    # ------------------------------------------------------------------
    # Private helpers (unchanged from original)
    # ------------------------------------------------------------------

    def _remove_section_headers(self, lyrics):
        cleaned = []
        section_header_pattern = re.compile(r"^\s*\[.*?\]\s*$")

        for line in lyrics.splitlines():
            if section_header_pattern.match(line):
                continue
            cleaned.append(line)

        return '\n'.join(cleaned)

    def _remove_non_lyric_parentheticals(self, lyrics):
        return re.sub(
            r'\((?:verse|chorus|bridge|hook|intro|outro|instrumental|spoken|refrain)[^)]*\)',
            '', lyrics, flags=re.IGNORECASE
        )

    def _remove_punctuation(self, lyrics):
        return re.sub(r"[^\w\s']", '', lyrics)

    def _remove_all_parentheticals(self, lyrics):
        return re.sub(r'\([^)]*\)', '', lyrics)

    def _merge_parentheticals(self, lyrics):
        lines = lyrics.splitlines()
        merged_lines = []
        parenthetical_pattern = re.compile(r"^\s*\([^)]{1,60}\)\s*$")

        for line in lines:
            stripped = line.strip()
            if parenthetical_pattern.match(stripped) and merged_lines:
                merged_lines[-1] = f'{merged_lines[-1].strip()} {stripped}'
            else:
                merged_lines.append(stripped)

        return '\n'.join(merged_lines)

    def _normalize_section_headers(self, lyrics):
        lines = lyrics.splitlines()
        cleaned = []

        for line in lines:
            match = re.search(r'(\[.*?\])', line)
            if match and not line.strip().startswith('['):
                header = match.group(1)
                lyric_part = line.replace(header, '').strip()
                if lyric_part:
                    cleaned.append(lyric_part)
                    cleaned.append(header)
                else:
                    cleaned.append(header)
            else:
                cleaned.append(line.strip())

        return '\n'.join(cleaned)

    def _normalize_whitespace(self, lyrics):
        lines = lyrics.splitlines()
        cleaned = []

        for line in lines:
            cleaned_line = re.sub(r'[ \t]+', ' ', line).strip()
            if cleaned_line:
                cleaned.append(cleaned_line)

        return '\n'.join(cleaned)