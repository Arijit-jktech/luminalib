'use client'; // Required for interactive state in Next.js App Router

import { useState } from 'react';
import { BookService } from '@/services/bookService';
import { Book } from '@/types/book';

export default function SearchPage() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Book[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsLoading(true);
    try {
      const data = await BookService.searchBooks(query);
      setResults(data);
    } catch (error) {
      console.error("Search failed:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold text-gray-900 mb-8">Semantic Library</h1>
        
        {/* Search Input Section */}
        <form onSubmit={handleSearch} className="flex gap-4 mb-12">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by concept (e.g., 'artificial intelligence ethics')..."
            className="flex-1 p-4 rounded-xl border border-gray-200 shadow-sm focus:ring-2 focus:ring-blue-500 outline-none"
          />
          <button 
            type="submit"
            className="px-8 py-4 bg-blue-600 text-white rounded-xl font-semibold hover:bg-blue-700 transition-colors"
          >
            {isLoading ? 'Thinking...' : 'Search'}
          </button>
        </form>

        {/* Results Grid */}
        <div className="grid gap-6">
          {results.map((book) => (
            <div key={book.id} className="p-6 bg-white rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
              <h2 className="text-xl font-bold text-gray-800">{book.title}</h2>
              <p className="text-sm text-blue-600 font-medium mb-2">{book.author}</p>
              <p className="text-gray-600 line-clamp-3">{book.summary}</p>
            </div>
          ))}
          {!isLoading && results.length === 0 && query && (
            <p className="text-center text-gray-500 mt-10">No books found matching that concept.</p>
          )}
        </div>
      </div>
    </div>
  );
}