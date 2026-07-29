export const getRadarData = (metrics) => {
  return [
    { metric: 'Vocab Richness', value: metrics.vocabularyRichness * 100, fullMark: 100 },
    { metric: 'Sentiment', value: metrics.sentimentScore * 100, fullMark: 100 },
    { metric: 'Line Length', value: (metrics.avgLineLength) * 100, fullMark: 100 },
    { metric: 'Rhyme Density', value: metrics.rhymeDensity * 100, fullMark: 100 },
    { metric: 'Repetition', value: metrics.repetitionRatio * 100, fullMark: 100 }
  ];
};

export const getTimelineData = (years) => {
  return years.map(yearEntry => ({
    year: yearEntry.year,
    vocabularyRichness: yearEntry.metrics.vocabularyRichness * 100,
    sentimentScore: yearEntry.metrics.sentimentScore * 100,
    emotionScore: yearEntry.metrics.emotionScore * 100
  }));
};

export const getEmotionTimelineData = (years) => {
  return years.map(yearEntry => ({
    year: yearEntry.year,
    joy: (yearEntry.emotions?.joy || 0) * 100,
    sadness: (yearEntry.emotions?.sadness || 0) * 100,
    anger: (yearEntry.emotions?.anger || 0) * 100,
    fear: (yearEntry.emotions?.fear || 0) * 100,
    surprise: (yearEntry.emotions?.surprise || 0) * 100,
  }));
};