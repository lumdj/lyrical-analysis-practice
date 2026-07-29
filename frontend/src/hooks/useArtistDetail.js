import { useState, useEffect } from 'react';
import { artistAPI } from '../services/api';

export const useArtistDetail = (artistName) => {
  const [artist, setArtist] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!artistName) return;

    const fetchArtistDetail = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Fetch all artist data in parallel
        const [artistData, years, metrics, words, emotions] = await Promise.all([
          artistAPI.getById(artistName),
          artistAPI.getYears(artistName),
          artistAPI.getMetrics(artistName),
          artistAPI.getWords(artistName),
          artistAPI.getEmotions(artistName)
        ]);

        // Combine all data
        setArtist({
          ...artistData,
          years: years,
          metrics: metrics,
          wordFrequency: words,
          emotionBreakdown: emotions
        });
      } catch (err) {
        setError(err.message);
        console.error('Error fetching artist detail:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchArtistDetail();
  }, [artistName]);

  return { artist, loading, error };
};