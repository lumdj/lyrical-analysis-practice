import { useState, useEffect } from 'react';
import { artistAPI } from '../services/api';

export const useArtistHighlights = (artistName) => {
  const [highlights, setHighlights] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!artistName) return;

    const fetchHighlights = async () => {
      try {
        setLoading(true);
        const data = await artistAPI.getHighlights(artistName);
        setHighlights(data);
      } catch (err) {
        console.error('Error fetching song highlights:', err);
        setHighlights([]);
      } finally {
        setLoading(false);
      }
    };

    fetchHighlights();
  }, [artistName]);

  return { highlights, loading };
};
