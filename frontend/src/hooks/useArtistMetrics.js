import { useState, useEffect } from 'react';
import { artistAPI } from '../services/api';

export const useArtistMetrics = (artistName) => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!artistName) return;

    const fetchMetrics = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await artistAPI.getMetrics(artistName);
        setMetrics(data);
      } catch (err) {
        setError(err.message);
        console.error('Error fetching artist metrics:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchMetrics();
  }, [artistName]);

  return { metrics, loading, error };
};
