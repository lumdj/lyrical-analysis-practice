import React from 'react';
import { Music } from 'lucide-react';

const Header = () => {
  return (
    <header className="text-center mb-8">
      <div className="flex items-center justify-center gap-3 mb-4">
        <Music className="w-8 h-8 text-indigo-600" />
        <h1 className="text-4xl font-bold text-gray-800">Lyrical Analysis Dashboard</h1>
      </div>
      <p className="text-lg text-gray-600 mb-6">
        Explore the lyrical complexity and evolution of your favorite artists
      </p>
    </header>
  );
};

export default Header;