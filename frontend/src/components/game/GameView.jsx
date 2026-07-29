import React, { useEffect } from 'react';
import { ChevronLeft, Zap, Music } from 'lucide-react';
import { useGameState } from '../../hooks/useGameState';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Legend } from 'recharts';
import { getRadarData } from '../../utils/chartHelpers';

const GameView = ({ onBack, pinnedArtist = null }) => {
  const { gameState, startNewGame, makeGuess, nextRound, getArtistValue, formatMetricValue } = useGameState();

  useEffect(() => {
    if (!gameState.artist1) {
      startNewGame(pinnedArtist);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (!gameState.artist1) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-50 via-white to-indigo-50 flex items-center justify-center">
        <div className="text-center">
          <Zap className="w-16 h-16 text-purple-600 mx-auto mb-4" />
          <h2 className="text-3xl font-bold text-gray-800 mb-4">Artist Battle!</h2>
          <p className="text-gray-600 mb-6">
            {pinnedArtist ? `See how ${pinnedArtist} stacks up against another artist` : 'Test your knowledge of lyrical analysis'}
          </p>
          <button
            onClick={() => startNewGame(pinnedArtist)}
            className="bg-purple-600 text-white px-8 py-3 rounded-lg hover:bg-purple-700 transition-colors duration-200 font-medium text-lg"
          >
            Start Game
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-white to-indigo-50">
      <div className="container mx-auto px-6 py-8">
        <div className="flex justify-between items-center mb-8">
          <button 
            onClick={onBack}
            className="flex items-center gap-2 text-purple-600 hover:text-purple-800 transition-colors duration-200"
          >
            <ChevronLeft className="w-5 h-5" />
            Back to Dashboard
          </button>
          <div className="text-center">
            <h1 className="text-2xl font-bold text-gray-800">Artist Battle</h1>
            <p className="text-gray-600">
              {gameState.totalRounds === 0 ? 
                'Ready to start!' : 
                `Score: ${gameState.score}/${gameState.totalRounds}`
              }
            </p>
          </div>
          <div className="w-20"></div>
        </div>

        {!gameState.showResults ? (
          <div className="max-w-4xl mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-gray-800 mb-4">
                Which artist has higher <span 
                  className="text-purple-600 cursor-help border-b-2 border-dotted border-purple-300" 
                  title={gameState.metric.description}
                >
                  {gameState.metric.label}
                </span>?
              </h2>
              <p className="text-gray-600">Click on the artist you think has the higher score</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {[gameState.artist1, gameState.artist2].map((artist) => (
                <div 
                  key={artist.id}
                  onClick={() => makeGuess(artist.id)}
                  className="bg-white rounded-2xl shadow-lg p-8 cursor-pointer hover:shadow-xl transform hover:scale-105 transition-all duration-300"
                >
                  <div className="text-center">
                    <div className="w-20 h-20 bg-gradient-to-br from-purple-500 to-indigo-600 rounded-full flex items-center justify-center mx-auto mb-4">
                      <Music className="w-10 h-10 text-white" />
                    </div>
                    <h3 className="text-2xl font-bold text-gray-800 mb-2">{artist.name}</h3>
                    <p className="text-gray-600">{artist.songCount} songs</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div className="max-w-6xl mx-auto">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-gray-800 mb-4">
                {gameState.userGuess === (getArtistValue(gameState.artist1, gameState.metric.key) > getArtistValue(gameState.artist2, gameState.metric.key) ? gameState.artist1.id : gameState.artist2.id) ? 
                  '🎉 Correct!' : '❌ Wrong!'}
              </h2>
              <p className="text-lg text-gray-600 mb-4">
                <span className="font-bold text-purple-600">{gameState.metric.label}</span> comparison:
              </p>
              <div className="flex justify-center gap-8 mb-6">
                {[gameState.artist1, gameState.artist2].map((artist) => {
                  const value = getArtistValue(artist, gameState.metric.key);
                  const isWinner = getArtistValue(gameState.artist1, gameState.metric.key) > getArtistValue(gameState.artist2, gameState.metric.key) ? 
                    artist.id === gameState.artist1.id : artist.id === gameState.artist2.id;
                  
                  return (
                    <div key={artist.id} className={`text-center p-4 rounded-lg ${isWinner ? 'bg-green-100 border-2 border-green-300' : 'bg-gray-100'}`}>
                      <h4 className="font-bold text-gray-800">{artist.name}</h4>
                      <p className="text-2xl font-bold text-purple-600">
                        {formatMetricValue(value, gameState.metric)}
                      </p>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Overlaid Radar Charts */}
            <div className="bg-white rounded-2xl shadow-lg p-8 mb-8">
              <h3 className="text-xl font-bold text-gray-800 mb-6 text-center">Complete Analysis Comparison</h3>
              <div className="h-96">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={getRadarData(gameState.artist1.metrics).map((item, index) => ({
                    ...item,
                    artist1: item.value,
                    artist2: getRadarData(gameState.artist2.metrics)[index].value
                  }))}>
                    <PolarGrid />
                    <PolarAngleAxis dataKey="metric" className="text-sm font-medium" />
                    <PolarRadiusAxis angle={90} domain={[0, 100]} className="text-xs" />
                    <Radar
                      name={gameState.artist1.name}
                      dataKey="artist1"
                      stroke="#8B5CF6"
                      fill="#8B5CF6"
                      fillOpacity={0.2}
                      strokeWidth={3}
                    />
                    <Radar
                      name={gameState.artist2.name}
                      dataKey="artist2"
                      stroke="#06B6D4"
                      fill="#06B6D4"
                      fillOpacity={0.2}
                      strokeWidth={3}
                    />
                    <Legend />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
              <p className="text-center text-sm text-gray-600 mt-4">
                The highlighted metric was: <span className="font-bold text-purple-600">{gameState.metric.label}</span>
              </p>
            </div>

            <div className="text-center">
              <button 
                onClick={nextRound}
                className="bg-purple-600 text-white px-8 py-3 rounded-lg hover:bg-purple-700 transition-colors duration-200 font-medium text-lg"
              >
                Next Round →
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default GameView;