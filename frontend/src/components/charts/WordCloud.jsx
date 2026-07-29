import React from 'react';

const WordCloud = ({ words }) => {
  console.log('WordCloud received:', words);

  if (!words || words.length === 0) {
    return <div className="text-center text-gray-500 text-sm">No word data available</div>;
  }

  let wordArray = words;
  if (typeof words === 'string') {
    try {
      wordArray = JSON.parse(words);
    } catch (e) {
      console.error('Failed to parse words:', e);
      return <div className="text-center text-red-500 text-sm">Error parsing word data</div>;
    }
  }

  if (!Array.isArray(wordArray)) {
    console.error('Words is not an array:', wordArray);
    return <div className="text-center text-red-500 text-sm">Invalid word data format</div>;
  }

  const maxCount = Math.max(...wordArray.map(w => w.count));
  const minCount = Math.min(...wordArray.map(w => w.count));
  
  const getFontSize = (count) => {
    const normalized = (count - minCount) / (maxCount - minCount);
    return 12 + normalized * 24; // Smaller range: 12px to 36px
  };
  
  return (
    <div className="flex flex-wrap gap-2 justify-center items-center min-h-[180px]">
      {wordArray.slice(0, 10).map((wordObj, index) => { // Show only top 10 words
        const fontSize = getFontSize(wordObj.count);
        const colors = ['text-indigo-600', 'text-purple-600', 'text-blue-600', 'text-cyan-600'];
        const colorClass = colors[index % colors.length];
        
        return (
          <span
            key={`${wordObj.word}-${index}`}
            className={`font-bold ${colorClass} hover:scale-110 transition-transform duration-200 cursor-default`}
            style={{
              fontSize: `${fontSize}px`,
              opacity: 0.7 + (fontSize / 36) * 0.3
            }}
            title={`${wordObj.word}: ${wordObj.count} occurrences`}
          >
            {wordObj.word}
          </span>
        );
      })}
    </div>
  );
};

export default WordCloud;