import { Book, IngestBookRequest } from '../types/book';
import { APIClient } from '../lib/api/client';

export const BookService = {
  /**
   * Performs a semantic (vector) search for books based on a conceptual query.
   */
  async searchBooks(query: string, limit: number = 5): Promise<Book[]> {
    const res = await APIClient.search(query, limit);
    if (Array.isArray(res)) return res as Book[];
    if (res && Array.isArray((res as any).results)) return (res as any).results as Book[];
    return [];
  },

  /**
   * Uploads a new book for the AI to "read" and index in the vector database.
   */
  async ingestBook(data: IngestBookRequest): Promise<{ message: string; book_id: number }> {
    return APIClient.ingestBook(data.title, data.author, data.content);
  }
};