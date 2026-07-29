import { useState } from 'react';
import { gameAPI } from '../services/api';

export const useGameState = () => {
  const [gameState, setGameState] = useState({
    artist1: null,
    artist2: null,
    metric: null,
    userGuess: null,
    showResults: false,
    score: 0,
    totalRounds: 0
  });

  const metrics = [
    { 
      key: 'vocabularyRichness', 
      label: 'Vocabulary Richness', 
      unit: '%',
      description: 'Measures the diversity and sophistication of word choice. Higher values indicate more varied and complex vocabulary usage.'
    },
    { 
      key: 'sentimentScore', 
      label: 'Sentiment Score', 
      unit: '%',
      description: 'Analyzes the emotional tone of lyrics. Higher values indicate more positive/uplifting content, lower values more negative/dark themes.'
    },
    { 
      key: 'emotionScore', 
      label: 'Emotion Score', 
      unit: '%',
      description: 'Measures emotional intensity and depth. Higher values indicate more emotionally expressive and passionate lyrics.'
    },
    { 
      key: 'uniqueWordCount', 
      label: 'Unique Word Count', 
      unit: '',
      description: 'Total number of distinct words used across all songs. Higher values indicate broader vocabulary range.'
    },
    { 
      key: 'avgLineLength', 
      label: 'Average Line Length', 
      unit: '',
      description: 'Average number of words per line. Longer lines often indicate more complex, narrative-style lyrics.'
    },
    { 
      key: 'rhymeDensity', 
      label: 'Rhyme Density', 
      unit: '%',
      description: 'Percentage of lines that rhyme with other lines. Higher values indicate more structured, traditional songwriting.'
    }
  ];

  const startNewGame = async (pinnedArtist = null) => {
    try {
      const data = await gameAPI.getRandomPair(pinnedArtist);
      const randomMetric = metrics[Math.floor(Math.random() * metrics.length)];
      
      setGameState(prev => ({
        artist1: data.artist1,
        artist2: data.artist2,
        metric: randomMetric,
        userGuess: null,
        showResults: false,
        score: prev.score,
        totalRounds: prev.totalRounds
      }));
    } catch (error) {
      console.error('Error starting new game:', error);
    }
  };

  const makeGuess = (artistId) => {
    const artist1Value = gameState.artist1.metrics[gameState.metric.key];
    const artist2Value = gameState.artist2.metrics[gameState.metric.key];
    
    const correctArtist = artist1Value > artist2Value ? gameState.artist1.id : gameState.artist2.id;
    const isCorrect = artistId === correctArtist;
    
    setGameState(prev => ({
      ...prev,
      userGuess: artistId,
      showResults: true,
      score: isCorrect ? prev.score + 1 : prev.score,
      totalRounds: prev.totalRounds + 1
    }));
  };

  const nextRound = () => {
    startNewGame();
  };

  const getArtistValue = (artist, metricKey) => {
    return artist?.metrics?.[metricKey] || 0;
  };

  const formatMetricValue = (value, metric) => {
    if (metric.unit === '%') {
      return `${(value * 100).toFixed(1)}%`;
    }
    return metric.key === 'avgLineLength' ? value.toFixed(1) : Math.round(value);
  };

  return {
    gameState,
    startNewGame,
    makeGuess,
    nextRound,
    getArtistValue,
    formatMetricValue
  };
};