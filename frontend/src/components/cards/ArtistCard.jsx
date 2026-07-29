import React from 'react';
import { Music } from 'lucide-react';
import RadarChart from '../charts/RadarChart';

const ArtistCard = ({ artist, metrics, onSelect }) => {
  return (
    <div
      onClick={onSelect}
      className="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow duration-300 cursor-pointer"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center flex-shrink-0">
            <Music className="w-6 h-6 text-white" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-gray-800">{artist.name}</h2>
            <p className="text-sm text-gray-600">{artist.songCount} songs</p>
          </div>
        </div>
        <button
          onClick={onSelect}
          className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors duration-200 font-medium text-sm whitespace-nowrap"
        >
          Explore →
        </button>
      </div>

      {/* Radar Chart */}
      <div>
        <h3 className="text-sm font-bold text-gray-700 mb-3 text-center">Overall Metrics</h3>
        <div className="h-64">
          {metrics && <RadarChart metrics={metrics} name={artist.name} />}
        </div>
      </div>
    </div>
  );
};

export default ArtistCard;
