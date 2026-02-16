'use client';

import { useState, useEffect } from 'react';
import SearchBar from '@/components/SearchBar';
import { APIClient } from '@/lib/api/client';

export default function Home() {
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [apiStatus, setApiStatus] = useState(false);

  useEffect(() => {
    // Check API health on mount
    const checkHealth = async () => {
      try {
        const health = await APIClient.health();
        setApiStatus(health.status === "healthy");
      } catch (error) {
        console.error("API is not available:", error);
        setApiStatus(false);
      }
    };

    checkHealth();
  }, []);

  const handleSearchResults = async (query: string) => {
    setIsLoading(true);
    setHasSearched(true);
    try {
      const result = await APIClient.search(query);
      setSearchResults(result.results || []);
    } catch (error) {
      console.error("Search failed:", error);
      setSearchResults([]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 to-slate-800 text-white">
      {/* Header Section */}
      <header className="border-b border-slate-700 bg-slate-900">
        <div className="mx-auto max-w-5xl px-6 py-8">
          <div className="flex flex-col items-center gap-4 text-center sm:items-start sm:text-left">
            <h1 className="text-5xl font-bold tracking-tight text-white sm:text-5xl">
              🌌 LuminaLib
            </h1>
            <p className="max-w-xl text-lg text-slate-300">
              AI-Powered Semantic Library. Discover books by abstract concepts, emotions, and themes.
            </p>
            <p className="text-sm mt-2">
              {apiStatus ? (
                <span className="text-green-400">✓ Backend Connected</span>
              ) : (
                <span className="text-red-400">✗ Backend Unavailable</span>
              )}
            </p>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-12">
        {/* Search Input Area */}
        <section className="mb-12">
          <div className="rounded-2xl bg-slate-800 p-2 shadow-2xl ring-1 ring-slate-700">
            <SearchBar onSearch={handleSearchResults} disabled={!apiStatus} />
          </div>
        </section>

        {/* Results Area */}
        <section>
          {isLoading ? (
            <div className="flex flex-col items-center justify-center py-20 gap-4">
              <div className="h-8 w-8 animate-spin rounded-full border-4 border-slate-600 border-t-blue-400" />
              <p className="text-slate-400 animate-pulse">Searching the library...</p>
            </div>
          ) : searchResults.length > 0 ? (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {searchResults.map((book: any) => (
                <div key={book.id} className="bg-slate-700 rounded-lg p-6 hover:bg-slate-600 transition-colors">
                  <h3 className="text-xl font-bold mb-2">{book.title}</h3>
                  <p className="text-slate-300 mb-2">by {book.author}</p>
                  <p className="text-slate-400 line-clamp-3">{book.content_summary}</p>
                </div>
              ))}
            </div>
          ) : hasSearched ? (
            <div className="text-center py-20">
              <p className="text-xl text-slate-400">No books found matching that concept.</p>
              <button 
                onClick={() => setHasSearched(false)}
                className="mt-4 text-blue-400 hover:text-blue-300 underline"
              >
                Clear search
              </button>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-20 text-center border-2 border-dashed border-zinc-200 dark:border-zinc-800 rounded-3xl">
              <p className="text-zinc-400 max-w-xs">
                Try searching for something like "the fragility of human memory" or "cyberpunk aesthetics."
              </p>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}