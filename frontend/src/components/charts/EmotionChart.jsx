import React from 'react';

const EmotionChart = ({ emotions }) => {
  if (!emotions) {
    return <div className="text-center text-gray-500">No emotion data available</div>;
  }

  const emotionConfig = [
    { key: 'joy', label: 'Joy', color: '#FCD34D', bg: 'bg-yellow-400' },
    { key: 'surprise', label: 'Surprise', color: '#A78BFA', bg: 'bg-purple-400' },
    { key: 'sadness', label: 'Sadness', color: '#60A5FA', bg: 'bg-blue-400' },
    { key: 'fear', label: 'Fear', color: '#34D399', bg: 'bg-emerald-400' },
    { key: 'anger', label: 'Anger', color: '#F87171', bg: 'bg-red-400' }
  ];
  
  return (
    <div className="space-y-3">
      {emotionConfig.map(emotion => (
        <div key={emotion.key}>
          <div className="flex justify-between items-center mb-1">
            <span className="text-sm font-medium text-gray-700">{emotion.label}</span>
            <span className="text-sm font-bold text-gray-800">
              {((emotions[emotion.key] || 0) * 100).toFixed(0)}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
            <div
              className={`${emotion.bg} h-full rounded-full transition-all duration-500`}
              style={{ width: `${(emotions[emotion.key] || 0) * 100}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
};

export default EmotionChart;