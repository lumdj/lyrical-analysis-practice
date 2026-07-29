import { useState, useEffect } from 'react';
import { artistAPI } from '../services/api';

export const useArtists = (searchQuery = '') => {
  const [artists, setArtists] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchArtists = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await artistAPI.getAll(searchQuery);
        setArtists(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    // Debounce search queries
    const timeoutId = setTimeout(fetchArtists, 300);
    return () => clearTimeout(timeoutId);
  }, [searchQuery]);

  return { artists, loading, error };
};