import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { getTimelineData } from '../../utils/chartHelpers';

const TimelineChart = ({ years }) => {
  const data = getTimelineData(years);

  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="year" />
        <YAxis domain={[0, 100]} />
        <Tooltip 
          formatter={(value, name) => [`${value.toFixed(1)}%`, name]}
          labelFormatter={(year) => `Year: ${year}`}
        />
        <Legend />
        <Line type="monotone" dataKey="vocabularyRichness" stroke="#4F46E5" strokeWidth={3} name="Vocabulary Richness" />
        <Line type="monotone" dataKey="sentimentScore" stroke="#10B981" strokeWidth={3} name="Sentiment Score" />
      </LineChart>
    </ResponsiveContainer>
  );
};

export default TimelineChart;