# 🔌 LuminaLib API Reference

Complete API endpoint documentation for LuminaLib backend.

## Base URL

```
Development:  http://localhost:8000
Production:   https://api.yourdomain.com
```

## API Version

All endpoints are prefixed with `/api/v1`

---

## Table of Contents

- [Authentication](#authentication)
- [Health Check](#health-check)
- [Books Management](#books-management)
- [Search](#search)
- [Analysis](#analysis)
- [Error Handling](#error-handling)

---

## Authentication

Currently, the API is open. OAuth2 will be added in Phase 2.

---

## Health Check

### Check API Status

**GET** `/api/v1/health`

Returns system health status.

**Response (200 OK)**
```json
{
  "status": "healthy",
  "intelligence_engine": "HuggingFace/Llama3",
  "database": "Connected"
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/health
```

---

## Books Management

### Ingest a Book

**POST** `/api/v1/books/ingest`

Add a new book to the library with automatic embedding generation.

**Request**
```json
{
  "title": "The Cosmic Horizon",
  "author": "A. Star",
  "content": "A deep dive into black holes and gravity..."
}
```

**Response (200 OK)**
```json
{
  "status": "success",
  "message": "Book 'The Cosmic Horizon' ingested successfully",
  "book_id": 1
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/books/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "title": "The Cosmic Horizon",
    "author": "A. Star",
    "content": "A deep dive into black holes..."
  }'
```

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `title` | string | Yes | Book title |
| `author` | string | Yes | Author name |
| `content` | string | Yes | Book content/summary |

**Errors**
- `500 Internal Server Error` - Processing failed

---

## Search

### Semantic Search

**POST** `/api/v1/search`

Search for books by semantic concepts, themes, or emotions.

**Request**
```json
{
  "query": "stories about existential dread",
  "limit": 5
}
```

**Response (200 OK)**
```json
{
  "status": "success",
  "query": "stories about existential dread",
  "results": [
    {
      "id": 2,
      "title": "Shadows of the Mind",
      "author": "E. P. Lore",
      "content_summary": "A psychological thriller exploring human consciousness..."
    }
  ]
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "finding peace after loss",
    "limit": 5
  }'
```

**Parameters**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `query` | string | Yes | - | Search concept/query |
| `limit` | integer | No | 5 | Max results to return |

**Search Tips**
- Use complete phrases: "stories about betrayal and redemption"
- Include emotions: "hopeful", "melancholic", "thrilling"
- Use abstract concepts: "nature and society", "morality vs survival"

**Response Fields**

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Book ID |
| `title` | string | Book title |
| `author` | string | Author name |
| `content_summary` | string | Content preview |

**Errors**
- `500 Internal Server Error` - Search failed

---

## Analysis

### Analyze Emotional Arc

**POST** `/api/v1/analyze`

Analyze the emotional progression through text (sentiment arc).

**Request**
```json
{
  "content": "The sun rose over the mountains...",
  "segments": 10
}
```

**Response (200 OK)**
```json
{
  "status": "success",
  "emotional_arc": [0.8, 0.7, 0.85, -0.2, -0.1, 0.3, 0.5, 0.9, 0.95, 0.8],
  "segments": 10
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "content": "The story began with hope...",
    "segments": 10
  }'
```

**Parameters**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `content` | string | Yes | - | Text to analyze |
| `segments` | integer | No | 10 | Number of sentiment samples |

**Response Fields**

| Field | Type | Description |
|-------|------|-------------|
| `emotional_arc` | array[float] | Sentiment scores (-1 to 1) |
| `segments` | integer | Number of segments analyzed |

**Sentiment Interpretation**
- `1.0` = Highly positive
- `0.5` = Somewhat positive
- `0.0` = Neutral
- `-0.5` = Somewhat negative
- `-1.0` = Highly negative

**Errors**
- `500 Internal Server Error` - Analysis failed

---

## Error Handling

### Error Response Format

All errors follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Status Codes

| Code | Meaning |
|------|---------|
| `200` | Success |
| `400` | Bad Request (invalid parameters) |
| `404` | Not Found |
| `500` | Internal Server Error |
| `503` | Service Unavailable (models loading) |

### Example Error Response

**Request**
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": ""}'
```

**Response (500)**
```json
{
  "detail": "Search query cannot be empty"
}
```

---

## Rate Limiting

Currently no rate limits. Will be added in Phase 2.

---

## API Documentation UI

Interactive API explorer available at:

```
http://localhost:8000/docs
```

This provides:
- ✅ All endpoints listed
- ✅ Try-it-out interface
- ✅ Request/response examples
- ✅ Auto-generated from code

---

## Webhooks

Not yet implemented. Planned for Phase 2.

---

## SDK/Client Libraries

### Python Example
```python
import requests

# Search
response = requests.post(
    "http://localhost:8000/api/v1/search",
    json={"query": "cosmic exploration", "limit": 5}
)
books = response.json()["results"]
```

### JavaScript Example
```typescript
// See frontend/src/lib/api/client.ts
import { APIClient } from "@/lib/api/client";

const results = await APIClient.search("cosmic exploration", 5);
```

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | Feb 11, 2026 | Initial API release |

---

**Last Updated:** February 11, 2026  
**API Version:** 1.0
