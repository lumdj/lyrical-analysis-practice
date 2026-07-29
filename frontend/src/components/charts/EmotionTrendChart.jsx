import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { getEmotionTimelineData } from '../../utils/chartHelpers';

const EMOTION_LINES = [
  { key: 'joy', label: 'Joy', color: '#FCD34D' },
  { key: 'surprise', label: 'Surprise', color: '#A78BFA' },
  { key: 'sadness', label: 'Sadness', color: '#60A5FA' },
  { key: 'fear', label: 'Fear', color: '#34D399' },
  { key: 'anger', label: 'Anger', color: '#F87171' },
];

const EmotionTrendChart = ({ years }) => {
  const data = getEmotionTimelineData(years);

  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="year" />
        <YAxis domain={[0, 100]} />
        <Tooltip formatter={(value, name) => [`${value.toFixed(1)}%`, name]} labelFormatter={(year) => `Year: ${year}`} />
        <Legend />
        {EMOTION_LINES.map(({ key, label, color }) => (
          <Line key={key} type="monotone" dataKey={key} stroke={color} strokeWidth={2} name={label} dot={false} />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
};

export default EmotionTrendChart;
