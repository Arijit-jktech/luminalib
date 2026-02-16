export interface Book {
  id: string;
  title: string;
  author: string;
  summary: string;
  sentiment_score: number;      // Overall emotional tone
  sentiment_arc: number[];      // The Llama-3 emotional trajectory
  similarity_score?: number;    // How close it is to the search concept
}

export interface IngestBookRequest {
  title: string;
  author: string;
  content: string;
}