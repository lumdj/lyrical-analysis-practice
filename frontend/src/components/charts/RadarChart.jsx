import React from 'react';
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Legend } from 'recharts';
import { getRadarData } from '../../utils/chartHelpers';

const CustomRadarChart = ({ metrics, name, color = "#4F46E5", showBaseline = false }) => {
  const data = getRadarData(metrics).map(item => ({ ...item, baseline: 50 }));

  return (
    <ResponsiveContainer width="100%" height="100%">
      <RadarChart data={data}>
        <PolarGrid />
        <PolarAngleAxis dataKey="metric" className="text-xs" />
        <PolarRadiusAxis angle={90} domain={[0, 100]} className="text-xs" />
        <Radar
          name={name}
          dataKey="value"
          stroke={color}
          fill={color}
          fillOpacity={0.2}
          strokeWidth={2}
        />
        {showBaseline && (
          <Radar
            name="Typical artist (50th percentile)"
            dataKey="baseline"
            stroke="#9CA3AF"
            fill="transparent"
            strokeWidth={1.5}
            strokeDasharray="4 4"
          />
        )}
        {showBaseline && <Legend />}
      </RadarChart>
    </ResponsiveContainer>
  );
};

export default CustomRadarChart;