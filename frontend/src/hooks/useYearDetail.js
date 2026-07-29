import { useState, useEffect } from 'react';
import { yearAPI } from '../services/api';

export const useYearDetail = (year, artistName) => {
  const [yearData, setYearData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!year || !artistName) return;

    const fetchYearDetail = async () => {
      try {
        setLoading(true);
        setError(null);

        const [songs, metrics, words, emotions] = await Promise.all([
          yearAPI.getSongs(year, artistName),
          yearAPI.getMetrics(year, artistName),
          yearAPI.getWords(year, artistName),
          yearAPI.getEmotions(year, artistName)
        ]);

        setYearData({
          year,
          songs: songs,
          metrics: metrics,
          wordFrequency: words,
          emotionBreakdown: emotions
        });
      } catch (err) {
        setError(err.message);
        console.error('Error fetching year detail:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchYearDetail();
  }, [year, artistName]);

  return { yearData, loading, error };
};
