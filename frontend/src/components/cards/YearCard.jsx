import React from 'react';
import { CalendarDays } from 'lucide-react';

const YearCard = ({ yearEntry, onSelect }) => {
  return (
    <div
      className="bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer transform hover:scale-105"
      onClick={onSelect}
    >
      <div className="relative">
        <div className="w-full h-32 bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center">
          <CalendarDays className="w-16 h-16 text-white opacity-50" />
        </div>
        <div className="absolute top-2 right-2 bg-black bg-opacity-70 text-white px-2 py-1 rounded text-xs">
          {yearEntry.songCount} songs
        </div>
      </div>

      <div className="p-4">
        <div className="flex items-center gap-2 mb-2">
          <CalendarDays className="w-4 h-4 text-indigo-600 flex-shrink-0" />
          <h3 className="text-sm font-bold text-gray-800">{yearEntry.year}</h3>
        </div>

        <div className="space-y-1 text-xs text-gray-600 mb-3">
          <div className="flex justify-between">
            <span>Vocab:</span>
            <span className="font-medium">{(yearEntry.metrics.vocabularyRichness * 100).toFixed(0)}%</span>
          </div>
          <div className="flex justify-between">
            <span>Sentiment:</span>
            <span className="font-medium">{(yearEntry.metrics.sentimentScore * 100).toFixed(0)}%</span>
          </div>
          <div className="flex justify-between">
            <span>Words:</span>
            <span className="font-medium">{yearEntry.metrics.uniqueWordCount}</span>
          </div>
        </div>

        <button className="w-full bg-indigo-600 text-white py-2 rounded text-xs hover:bg-indigo-700 transition-colors duration-200 font-medium">
          View Details
        </button>
      </div>
    </div>
  );
};

export default YearCard;
