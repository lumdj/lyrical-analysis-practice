const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// ... rest stays the same
// Generic fetch wrapper with error handling
const fetchAPI = async (endpoint, options = {}) => {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('API request failed:', error);
    throw error;
  }
};

// Artist endpoints
export const artistAPI = {
  getAll: (searchQuery = '') => {
    const query = searchQuery ? `?search=${encodeURIComponent(searchQuery)}` : '';
    return fetchAPI(`/artists${query}`);
  },

  getById: (artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}`);
  },

  getYears: (artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/years`);
  },

  getMetrics: (artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/metrics`);
  },

  getWords: (artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/words`);
  },

  getEmotions: (artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/emotions`);
  },

  getHighlights: (artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/songs/highlights`);
  }
};

// Year endpoints (replaces the old album endpoints — this dataset has no
// album info, so year is the available drill-down grouping)
export const yearAPI = {
  getSongs: (year, artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/years/${year}/songs`);
  },

  getMetrics: (year, artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/years/${year}/metrics`);
  },

  getWords: (year, artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/years/${year}/words`);
  },

  getEmotions: (year, artistName) => {
    return fetchAPI(`/artists/${encodeURIComponent(artistName)}/years/${year}/emotions`);
  }
};

// Game endpoints
export const gameAPI = {
  getRandomPair: (pinnedArtist = null) => {
    const query = pinnedArtist ? `?artist=${encodeURIComponent(pinnedArtist)}` : '';
    return fetchAPI(`/game/random-pair${query}`);
  }
};