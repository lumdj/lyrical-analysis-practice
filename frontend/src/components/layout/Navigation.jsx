import React from 'react';
import { Zap } from 'lucide-react';

const Navigation = ({ view, setView, onGameStart }) => {
  return (
    <div className="flex gap-4 justify-center mb-8">
      <button 
        onClick={() => setView('artists')}
        className={`px-6 py-3 rounded-lg font-medium transition-colors duration-200 ${
          view === 'artists' 
            ? 'bg-indigo-600 text-white' 
            : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
        }`}
      >
        Explore Artists
      </button>
      <button 
        onClick={() => {
          setView('game');
          if (onGameStart) onGameStart();
        }}
        className={`px-6 py-3 rounded-lg font-medium transition-colors duration-200 flex items-center gap-2 ${
          view === 'game' 
            ? 'bg-purple-600 text-white' 
            : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
        }`}
      >
        <Zap className="w-4 h-4" />
        Artist Battle
      </button>
    </div>
  );
};

export default Navigation;