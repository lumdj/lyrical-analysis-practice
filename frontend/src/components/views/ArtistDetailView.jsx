import React from 'react';
import { ChevronLeft, Music, TrendingUp, Swords, Star } from 'lucide-react';
import { useArtistDetail } from '../../hooks/useArtistDetail';
import { useArtistHighlights } from '../../hooks/useArtistHighlights';
import LoadingSpinner from '../layout/LoadingSpinner';
import YearCard from '../cards/YearCard';
import MetricStats from '../cards/MetricStats';
import SongHighlights from '../cards/SongHighlights';
import RadarChart from '../charts/RadarChart';
import WordCloud from '../charts/WordCloud';
import EmotionChart from '../charts/EmotionChart';
import TimelineChart from '../charts/TimelineChart';
import EmotionTrendChart from '../charts/EmotionTrendChart';

const ArtistDetailView = ({ artistName, onYearSelect, onBack, onPlayGame }) => {
  const { artist, loading, error } = useArtistDetail(artistName);
  const { highlights, loading: highlightsLoading } = useArtistHighlights(artistName);

  if (loading) return <LoadingSpinner />;
  if (error) return <div className="text-center text-red-600">Error: {error}</div>;
  if (!artist) return null;

  const hasYearData = artist.years && artist.years.length > 0;

  return (
    <div className="space-y-8">
      {/* Back button and header */}
      <div className="flex items-center justify-between gap-4 mb-8">
        <div className="flex items-center gap-4">
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-indigo-600 hover:text-indigo-800 transition-colors duration-200"
          >
            <ChevronLeft className="w-5 h-5" />
            Back to Artists
          </button>
          <div className="flex items-center gap-3">
            <Music className="w-6 h-6 text-indigo-600" />
            <h1 className="text-3xl font-bold text-gray-800">{artist.name}</h1>
          </div>
        </div>

        {onPlayGame && (
          <button
            onClick={() => onPlayGame(artist.name)}
            className="flex items-center gap-2 bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 transition-colors duration-200 font-medium text-sm whitespace-nowrap"
          >
            <Swords className="w-4 h-4" />
            Compare in Battle Mode
          </button>
        )}
      </div>

      {/* Artist Summary Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="bg-white rounded-2xl shadow-lg p-8">
          <h3 className="text-xl font-bold text-gray-800 mb-6 text-center">{artist.name} - Overall Analysis</h3>
          <div className="h-80">
            <RadarChart metrics={artist.metrics} name={artist.name} showBaseline />
          </div>
          <p className="text-xs text-gray-500 text-center mt-2">
            Each axis is a percentile rank against every artist in the dataset — the dashed line marks the 50th percentile.
          </p>
        </div>

        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-4 text-center">Most Used Words</h3>
            <WordCloud words={artist.wordFrequency} />
          </div>
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-4 text-center">Emotion Breakdown</h3>
            <EmotionChart emotions={artist.emotionBreakdown} />
          </div>
        </div>
      </div>

      {/* Numeric metric readouts */}
      <div className="bg-white rounded-2xl shadow-lg p-8">
        <h2 className="text-xl font-bold text-gray-800 mb-6">Metrics in Detail</h2>
        <MetricStats metrics={artist.metrics} />
      </div>

      {/* Standout tracks across the full catalog */}
      {!highlightsLoading && highlights.length > 0 && (
        <div className="bg-white rounded-2xl shadow-lg p-8">
          <div className="flex items-center gap-2 mb-6">
            <Star className="w-5 h-5 text-indigo-600" />
            <h2 className="text-xl font-bold text-gray-800">Standout Tracks</h2>
          </div>
          <SongHighlights highlights={highlights} />
        </div>
      )}

      {/* Timeline + year breakdown — only shown when the source dataset carries release years */}
      {hasYearData ? (
        <>
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <div className="flex items-center gap-2 mb-6">
              <TrendingUp className="w-5 h-5 text-indigo-600" />
              <h2 className="text-xl font-bold text-gray-800">Evolution Over Time</h2>
            </div>
            <div className="h-80">
              <TimelineChart years={artist.years} />
            </div>
          </div>

          <div className="bg-white rounded-2xl shadow-lg p-8">
            <div className="flex items-center gap-2 mb-6">
              <TrendingUp className="w-5 h-5 text-indigo-600" />
              <h2 className="text-xl font-bold text-gray-800">Emotion Trends Over Time</h2>
            </div>
            <div className="h-80">
              <EmotionTrendChart years={artist.years} />
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
            {artist.years.map(yearEntry => (
              <YearCard
                key={yearEntry.id}
                yearEntry={yearEntry}
                onSelect={() => onYearSelect(yearEntry.year)}
              />
            ))}
          </div>
        </>
      ) : (
        <div className="text-center text-gray-500 py-8">
          No release-year data available for this artist's source dataset.
        </div>
      )}
    </div>
  );
};

export default ArtistDetailView;
