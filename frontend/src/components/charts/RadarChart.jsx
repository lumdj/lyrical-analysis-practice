import React from 'react';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts';
import { getRadarData } from '../../utils/chartHelpers';
import { METRIC_DESCRIPTIONS } from '../../utils/metricDescriptions';

const RADAR_LABEL_TO_KEY = {
  'Vocab Richness': 'vocabularyRichness',
  'Sentiment': 'sentimentScore',
  'Line Length': 'avgLineLength',
  'Rhyme Density': 'rhymeDensity',
  'Repetition': 'repetitionRatio',
};

const AngleTick = ({ x, y, textAnchor, payload }) => {
  const description = METRIC_DESCRIPTIONS[RADAR_LABEL_TO_KEY[payload.value]];
  return (
    <text x={x} y={y} textAnchor={textAnchor} className="text-xs cursor-help" fill="#666">
      {description && <title>{description}</title>}
      {payload.value}
    </text>
  );
};

const CustomRadarChart = ({ metrics, name, color = "#4F46E5" }) => {
  const data = getRadarData(metrics);

  return (
    <ResponsiveContainer width="100%" height="100%">
      <RadarChart data={data} margin={{ top: 15, right: 40, bottom: 15, left: 40 }}>
        <PolarGrid />
        <PolarAngleAxis dataKey="metric" tick={<AngleTick />} />
        <PolarRadiusAxis angle={90} domain={[0, 100]} className="text-xs" />
        <Radar
          name={name}
          dataKey="value"
          stroke={color}
          fill={color}
          fillOpacity={0.2}
          strokeWidth={2}
        />
      </RadarChart>
    </ResponsiveContainer>
  );
};

export default CustomRadarChart;
