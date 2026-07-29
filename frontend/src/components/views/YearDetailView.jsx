import React from 'react';
import { ChevronLeft, CalendarDays, BarChart3 } from 'lucide-react';
import { useYearDetail } from '../../hooks/useYearDetail';
import LoadingSpinner from '../layout/LoadingSpinner';
import RadarChart from '../charts/RadarChart';
import WordCloud from '../charts/WordCloud';
import EmotionChart from '../charts/EmotionChart';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const YearDetailView = ({ year, artistName, onBack }) => {
  const { yearData, loading, error } = useYearDetail(year, artistName);

  if (loading) return <LoadingSpinner />;
  if (error) return <div className="text-center text-red-600">Error: {error}</div>;
  if (!yearData) return null;

  return (
    <div className="space-y-8">
      {/* Back button and header */}
      <div className="flex items-center gap-4 mb-8">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-indigo-600 hover:text-indigo-800 transition-colors duration-200"
        >
          <ChevronLeft className="w-5 h-5" />
          Back to {artistName}
        </button>
        <div className="flex items-center gap-3">
          <CalendarDays className="w-6 h-6 text-indigo-600" />
          <h1 className="text-3xl font-bold text-gray-800">
            {artistName} <span className="text-gray-400 font-normal">—</span> {yearData.year}
          </h1>
        </div>
      </div>

      {/* Radar Chart and Word/Emotion Analysis */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="bg-white rounded-2xl shadow-lg p-8">
          <h2 className="text-xl font-bold text-gray-800 mb-6">Overall Metrics</h2>
          <div className="h-80">
            <RadarChart metrics={yearData.metrics} name={String(yearData.year)} />
          </div>
        </div>

        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-xl font-bold text-gray-800 mb-4 text-center">Most Used Words</h2>
            <WordCloud words={yearData.wordFrequency} />
          </div>
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-xl font-bold text-gray-800 mb-4 text-center">Emotion Breakdown</h2>
            <EmotionChart emotions={yearData.emotionBreakdown} />
          </div>
        </div>
      </div>

      {/* Detailed Metrics */}
      <div className="bg-white rounded-2xl shadow-lg p-8">
        <h2 className="text-xl font-bold text-gray-800 mb-6">Detailed Analysis</h2>
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {[
            { label: 'Vocabulary Richness', value: yearData.metrics.vocabularyRichness, format: 'percent' },
            { label: 'Unique Word Count', value: yearData.metrics.uniqueWordCount, format: 'number' },
            { label: 'Sentiment Score', value: yearData.metrics.sentimentScore, format: 'percent' },
            { label: 'Emotion Score', value: yearData.metrics.emotionScore, format: 'percent' },
            { label: 'Average Line Length', value: yearData.metrics.avgLineLength, format: 'decimal' },
            { label: 'Rhyme Density', value: yearData.metrics.rhymeDensity, format: 'percent' },
            { label: 'Repetition Ratio', value: yearData.metrics.repetitionRatio, format: 'percent' }
          ].map(metric => (
            <div key={metric.label} className="bg-gradient-to-br from-indigo-50 to-purple-50 p-6 rounded-xl border border-indigo-100">
              <div className="text-sm font-medium text-gray-600 mb-2">{metric.label}</div>
              <div className="text-3xl font-bold text-indigo-600">
                {metric.format === 'percent' ? `${(metric.value * 100).toFixed(1)}%` :
                 metric.format === 'decimal' ? metric.value.toFixed(1) :
                 metric.value.toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Songs List */}
      {yearData.songs && yearData.songs.length > 0 && (
        <div className="bg-white rounded-2xl shadow-lg p-8">
          <div className="flex items-center gap-2 mb-6">
            <BarChart3 className="w-5 h-5 text-indigo-600" />
            <h2 className="text-xl font-bold text-gray-800">Individual Songs</h2>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={yearData.songs}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                <YAxis domain={[0, 1]} />
                <Tooltip
                  formatter={(value, name) => [
                    `${(value * 100).toFixed(1)}%`,
                    name === 'vocabularyRichness' ? 'Vocabulary Richness' : 'Sentiment Score'
                  ]}
                />
                <Legend />
                <Bar dataKey="vocabularyRichness" fill="#4F46E5" name="Vocabulary Richness" />
                <Bar dataKey="sentimentScore" fill="#10B981" name="Sentiment Score" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};

export default YearDetailView;
