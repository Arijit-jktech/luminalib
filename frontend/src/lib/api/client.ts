/**
 * Determine the API URL based on environment.
 * 
 * CRITICAL: The browser (client-side) can only reach localhost via exposed ports,
 * NOT internal Docker hostnames. Internal hostnames (lumina_api) only work for
 * server-to-server communication within the Docker network.
 * 
 * - Docker Compose: http://localhost:8000 (via port mapping 8000:8000)
 * - Local dev: http://localhost:8000
 * - Production: Override via NEXT_PUBLIC_API_URL env var
 */
const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class APIClient {
  /**
   * Search books by semantic concept
   */
  static async search(query: string, limit: number = 5) {
    try {
      const response = await fetch(`${API_URL}/api/v1/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, limit }),
      });

      if (!response.ok) {
        throw new Error(`Search failed: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error("API Error:", error);
      throw error;
    }
  }

  /**
   * Ingest a new book
   */
  static async ingestBook(title: string, author: string, content: string) {
    try {
      const response = await fetch(`${API_URL}/api/v1/books/ingest`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, author, content }),
      });

      if (!response.ok) {
        throw new Error(`Ingestion failed: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error("API Error:", error);
      throw error;
    }
  }

  /**
   * Analyze emotional arc of text
   */
  static async analyzeEmotion(content: string, segments: number = 10) {
    try {
      const response = await fetch(`${API_URL}/api/v1/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content, segments }),
      });

      if (!response.ok) {
        throw new Error(`Analysis failed: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error("API Error:", error);
      throw error;
    }
  }

  /**
   * Check API health
   */
  static async health() {
    try {
      const response = await fetch(`${API_URL}/api/v1/health`);

      if (!response.ok) {
        throw new Error(`Health check failed: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error("API Error:", error);
      throw error;
    }
  }
}
