import React, { useState, useEffect } from 'react';
import Header from './components/layout/Header';
import SearchBar from './components/layout/SearchBar';
import Navigation from './components/layout/Navigation';
import LoadingSpinner from './components/layout/LoadingSpinner';
import ArtistsView from './components/views/ArtistsView';
import ArtistDetailView from './components/views/ArtistDetailView';
import YearDetailView from './components/views/YearDetailView';
import GameView from './components/game/GameView';
import { artistAPI } from './services/api';

const App = () => {
  const [selectedArtistName, setSelectedArtistName] = useState(null);
  const [selectedYear, setSelectedYear] = useState(null);
  const [battleArtist, setBattleArtist] = useState(null);
  const [view, setView] = useState('artists');
  const [searchQuery, setSearchQuery] = useState('');

  // Fetch artists
  const [artists, setArtists] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch artists with search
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

    // Debounce search
    const timeoutId = setTimeout(fetchArtists, 300);
    return () => clearTimeout(timeoutId);
  }, [searchQuery]);

  const handleArtistSelect = (artistName) => {
    setSelectedArtistName(artistName);
    setSelectedYear(null);
    setView('artist-detail');
  };

  const handleYearSelect = (year) => {
    setSelectedYear(year);
    setView('year-detail');
  };

  const handlePlayGame = (artistName) => {
    setBattleArtist(artistName);
    setView('game');
  };

  const handleBack = () => {
    if (view === 'year-detail') {
      setView('artist-detail');
      setSelectedYear(null);
    } else if (view === 'artist-detail') {
      setView('artists');
      setSelectedArtistName(null);
      setSelectedYear(null);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-cyan-50">
      <div className="container mx-auto px-6 py-8">
        {view !== 'game' && (
          <>
            <Header />
            <Navigation view={view} setView={setView} onGameStart={() => setBattleArtist(null)} />
            {view === 'artists' && (
              <SearchBar
                searchQuery={searchQuery}
                setSearchQuery={setSearchQuery}
                resultCount={artists.length}
              />
            )}
          </>
        )}

        {loading && view === 'artists' && <LoadingSpinner />}
        {error && <div className="text-center text-red-600">Error: {error}</div>}

        {!loading && !error && (
          <>
            {view === 'artists' && (
              <ArtistsView
                artists={artists}
                onArtistSelect={handleArtistSelect}
                searchQuery={searchQuery}
                setSearchQuery={setSearchQuery}
              />
            )}

            {view === 'artist-detail' && selectedArtistName && (
              <ArtistDetailView
                artistName={selectedArtistName}
                onYearSelect={handleYearSelect}
                onBack={handleBack}
                onPlayGame={handlePlayGame}
              />
            )}

            {view === 'year-detail' && selectedYear && selectedArtistName && (
              <YearDetailView
                year={selectedYear}
                artistName={selectedArtistName}
                onBack={handleBack}
              />
            )}

            {view === 'game' && (
              <GameView
                pinnedArtist={battleArtist}
                onBack={() => {
                  setView('artists');
                  setBattleArtist(null);
                }}
              />
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default App;
