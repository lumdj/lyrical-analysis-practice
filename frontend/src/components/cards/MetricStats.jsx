import React from 'react';

const METRIC_FIELDS = [
  { key: 'vocabularyRichness', label: 'Vocabulary Richness', format: 'percent' },
  { key: 'uniqueWordCount', label: 'Unique Word Count', format: 'number' },
  { key: 'sentimentScore', label: 'Sentiment Score', format: 'percent' },
  { key: 'emotionScore', label: 'Emotion Score', format: 'percent' },
  { key: 'avgLineLength', label: 'Average Line Length', format: 'decimal' },
  { key: 'rhymeDensity', label: 'Rhyme Density', format: 'percent' },
  { key: 'repetitionRatio', label: 'Repetition Ratio', format: 'percent' },
];

const formatMetric = (value, format) => {
  if (format === 'percent') return `${(value * 100).toFixed(1)}%`;
  if (format === 'decimal') return value.toFixed(1);
  return value.toLocaleString();
};

const MetricStats = ({ metrics }) => {
  if (!metrics) return null;

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
      {METRIC_FIELDS.map(({ key, label, format }) => (
        <div key={key} className="bg-gradient-to-br from-indigo-50 to-purple-50 p-4 rounded-xl border border-indigo-100">
          <div className="text-xs font-medium text-gray-600 mb-1">{label}</div>
          <div className="text-2xl font-bold text-indigo-600">{formatMetric(metrics[key], format)}</div>
        </div>
      ))}
    </div>
  );
};

export default MetricStats;
