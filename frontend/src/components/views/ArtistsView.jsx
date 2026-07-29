import React from 'react';
import { Music } from 'lucide-react';
import ArtistCard from '../cards/ArtistCard';
import { useArtistMetrics } from '../../hooks/useArtistMetrics';
import LoadingSpinner from '../layout/LoadingSpinner';

const ArtistCardWithData = ({ artist, onSelect }) => {
  const { metrics, loading } = useArtistMetrics(artist.name);

  if (loading || !metrics) {
    return (
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <LoadingSpinner />
      </div>
    );
  }

  return <ArtistCard artist={artist} metrics={metrics} onSelect={() => onSelect(artist.name)} />;
};

const ArtistsView = ({ artists, onArtistSelect, searchQuery, setSearchQuery }) => {
  if (artists.length === 0 && searchQuery) {
    return (
      <div className="text-center py-16">
        <Music className="w-16 h-16 text-gray-300 mx-auto mb-4" />
        <h3 className="text-xl font-bold text-gray-600 mb-2">No artists found</h3>
        <p className="text-gray-500">Try a different search term</p>
        <button
          onClick={() => setSearchQuery('')}
          className="mt-4 text-indigo-600 hover:text-indigo-800 font-medium"
        >
          Clear search
        </button>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      {artists.map(artist => (
        <ArtistCardWithData 
          key={artist.id}
          artist={artist}
          onSelect={onArtistSelect}
        />
      ))}
    </div>
  );
};

export default ArtistsView;