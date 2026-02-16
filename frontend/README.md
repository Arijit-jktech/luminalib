# 🎨 LuminaLib Frontend

Next.js-based frontend for LuminaLib intelligent library system.

## Overview

The frontend provides:
- **Semantic Search Interface** - Search books by concepts and emotions
- **Results Display** - Clean visualization of search results
- **Sentiment Visualization** - Charts showing emotional arc
- **Responsive Design** - Works on desktop, tablet, mobile

---

## Quick Start

### Local Development

```bash
# Install Node.js 18+ (https://nodejs.org)

# Install dependencies
npm install

# Set up environment
echo 'NEXT_PUBLIC_API_URL=http://localhost:8000' > .env.local

# Run development server
npm run dev

# Open http://localhost:3000
```

### Using Docker (Multi-Stage Build)

**Development Mode** (with hot-reload):
```bash
# Build development image
docker build --target development -t lumina_web:dev ./frontend

# Run development container
docker run -p 3000:3000 \
  -v ./frontend/src:/app/src \
  -e NEXT_PUBLIC_API_URL=http://localhost:8000 \
  lumina_web:dev
```

**Production Mode** (optimized):
```bash
# Build production image (~55% smaller)
docker build --target production -t lumina_web:prod ./frontend

# Run production container
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=https://api.yourdomain.com \
  lumina_web:prod
```

### Via Docker Compose

```bash
# Development (from project root)
./run.sh dev

# Production
./run.sh prod

# Build specific environment
./run.sh build --dev    # Development images only
./run.sh build --prod   # Production images only
```

📚 **More:** See [DOCKER_GUIDE.md](../DOCKER_GUIDE.md) for complete Docker documentation

---

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx              # Root layout
│   │   ├── page.tsx                # Home page
│   │   ├── globals.css             # Global styles
│   │   └── search/
│   │       └── page.tsx            # Search page
│   ├── components/                 # React components
│   │   ├── SearchBar.tsx           # Search input
│   │   ├── SentimentChart.tsx      # Chart visualization
│   │   └── ...
│   ├── services/
│   │   └── bookService.ts          # Business logic
│   ├── lib/
│   │   └── api/
│   │       └── client.ts           # API client
│   └── types/
│       └── book.ts                 # TypeScript types
├── package.json
├── tsconfig.json
├── next.config.ts
├── tailwind.config.ts
└── Dockerfile
```

---

## Development

### Available Scripts

```bash
# Start dev server (with hot reload)
npm run dev

# Build for production
npm run build

# Start production server
npm run start

# Run ESLint
npm run lint
```

### Creating Components

```tsx
// src/components/MyComponent.tsx
'use client';

interface MyComponentProps {
  title: string;
}

export default function MyComponent({ title }: MyComponentProps) {
  return <div className="text-2xl font-bold">{title}</div>;
}
```

### Using the API Client

```typescript
import { APIClient } from '@/lib/api/client';

// Search books
const results = await APIClient.search("cosmic exploration");

// Analyze emotions
const arc = await APIClient.analyzeEmotion("text content");

// Check API health
const health = await APIClient.health();
```

---

## Tech Stack

| Technology | Purpose |
|-----------|---------|
| **Next.js 14+** | React framework |
| **React 19** | UI library |
| **TypeScript** | Type safety |
| **Tailwind CSS** | Styling |
| **Chart.js** | Data visualization |

---

## Environment Variables

```env
# API endpoint (must start with http:// or https://)
NEXT_PUBLIC_API_URL=http://localhost:8000

# Production
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## Key Components

### SearchBar
Input component for semantic search queries

### SentimentChart
Line chart visualization of emotional arc progression

### APIClient
Singleton for all backend API communication

---

## Troubleshooting

**"Cannot find module" errors:**
```bash
rm -rf .next node_modules
npm install
npm run dev
```

**Styling not loading:**
```bash
npm run build
```

**API connection failed:**
```bash
# Verify backend is running
curl http://localhost:8000/api/v1/health
```

See [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md) for more help.

---

## Documentation

- [Backend README](../backend/README.md) - Backend setup & API
- [API_REFERENCE.md](../docs/API_REFERENCE.md) - API endpoints
- [CONTRIBUTING.md](../docs/CONTRIBUTING.md) - Development guide
- [ARCHITECTURE.md](../ARCHITECTURE.md) - System design
- [SERVICES.md](./docs/SERVICES.md) - Service layer

---

**Last Updated:** February 11, 2026  
**Version:** 1.0  
**Node:** 18+  
**Next.js:** 14+
