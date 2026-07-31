import React from 'react';
import { Sparkles, Smile, Frown, Repeat, RotateCw, AlignLeft } from 'lucide-react';

const HIGHLIGHT_CONFIG = {
  'Most Vocabulary-Rich': { icon: Sparkles, color: 'text-indigo-600', bg: 'from-indigo-50 to-indigo-100', format: 'percent' },
  'Happiest Track': { icon: Smile, color: 'text-yellow-600', bg: 'from-yellow-50 to-yellow-100', format: 'percent' },
  'Saddest Track': { icon: Frown, color: 'text-blue-600', bg: 'from-blue-50 to-blue-100', format: 'percent' },
  'Highest Rhyme Density': { icon: Repeat, color: 'text-purple-600', bg: 'from-purple-50 to-purple-100', format: 'percent' },
  'Most Repetitive': { icon: RotateCw, color: 'text-pink-600', bg: 'from-pink-50 to-pink-100', format: 'percent' },
  'Longest Lines': { icon: AlignLeft, color: 'text-cyan-600', bg: 'from-cyan-50 to-cyan-100', format: 'wordsPerLine' },
};

const formatValue = (value, format) => {
  if (format === 'percent') return `${(value * 100).toFixed(0)}%`;
  if (format === 'wordsPerLine') return `${value.toFixed(1)} words/line`;
  return value;
};

const SongHighlights = ({ highlights, compact = false }) => {
  if (!highlights || highlights.length === 0) {
    return <div className="text-center text-gray-500 text-sm">No standout tracks available</div>;
  }

  if (compact) {
    return (
      <div className="space-y-3">
        {highlights.map(h => {
          const config = HIGHLIGHT_CONFIG[h.label] || { icon: Sparkles, color: 'text-gray-600', bg: 'from-gray-50 to-gray-100', format: 'percent' };
          const Icon = config.icon;

          return (
            <div key={h.label} className={`bg-gradient-to-br ${config.bg} rounded-lg p-3 border border-gray-100`}>
              <div className="flex items-center gap-2 mb-1">
                <Icon className={`w-3.5 h-3.5 ${config.color} flex-shrink-0`} />
                <span className="text-[11px] font-bold uppercase tracking-wide text-gray-600">{h.label}</span>
              </div>
              <p className="text-sm font-bold text-gray-800 truncate" title={h.title}>{h.title}</p>
              <p className={`text-xs font-medium ${config.color}`}>{formatValue(h.value, config.format)}</p>
            </div>
          );
        })}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {highlights.map(h => {
        const config = HIGHLIGHT_CONFIG[h.label] || { icon: Sparkles, color: 'text-gray-600', bg: 'from-gray-50 to-gray-100', format: 'percent' };
        const Icon = config.icon;

        return (
          <div key={h.label} className={`bg-gradient-to-br ${config.bg} rounded-xl p-5 border border-gray-100`}>
            <div className="flex items-center gap-2 mb-2">
              <Icon className={`w-4 h-4 ${config.color}`} />
              <span className="text-xs font-bold uppercase tracking-wide text-gray-600">{h.label}</span>
            </div>
            <p className="text-lg font-bold text-gray-800 truncate" title={h.title}>{h.title}</p>
            <p className={`text-sm font-medium ${config.color}`}>{formatValue(h.value, config.format)}</p>
          </div>
        );
      })}
    </div>
  );
};

export default SongHighlights;
