'use client';

import { useState } from 'react';

interface SearchBarProps {
  onSearch: (query: string) => void;
  disabled?: boolean;
}

export default function SearchBar({ onSearch, disabled = false }: SearchBarProps) {
  const [query, setQuery] = useState('');

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || disabled) return;

    onSearch(query);
  };

  return (
    <form onSubmit={handleSearch} className="flex w-full gap-2">
      <input
        type="text"
        placeholder={disabled ? "Backend unavailable..." : "Search for concepts, themes, or emotions..."}
        className="flex-1 p-3 rounded-lg border border-slate-600 bg-slate-700 text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-400 disabled:opacity-50"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        disabled={disabled}
      />
      <button 
        type="submit"
        disabled={disabled}
        className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed text-white px-6 py-2 rounded-lg transition-colors font-medium"
      >
        Search
      </button>
    </form>
  );
}