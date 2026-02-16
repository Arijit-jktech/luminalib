# ============================================================================
# Build argument for selecting environment (development or production)
# ============================================================================
ARG TARGET=development

# ============================================================================
# STAGE 1: DEPENDENCIES - Shared base for dev and prod
# ============================================================================
FROM node:20-alpine AS dependencies
WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies with cache mount
RUN --mount=type=cache,target=/root/.npm \
    npm ci

# ============================================================================
# STAGE 2: DEVELOPMENT - Hot-reload environment
# ============================================================================
FROM dependencies AS development
ENV NODE_ENV=development

# Copy all source files
COPY next.config.ts tsconfig.json tailwind.config.ts postcss.config.mjs eslint.config.mjs ./
COPY src ./src
COPY public ./public

RUN chown -R node:node /app
USER node

EXPOSE 3000
CMD ["npm", "run", "dev"]

# ============================================================================
# STAGE 3: BUILDER - Build production bundle
# ============================================================================
FROM dependencies AS builder
ENV NODE_ENV=production

COPY next.config.ts tsconfig.json tailwind.config.ts postcss.config.mjs ./
COPY src ./src
COPY public ./public

RUN npm run build

# ============================================================================
# STAGE 4: PRODUCTION - Optimized runtime
# ============================================================================
FROM node:20-alpine AS production
WORKDIR /app
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1

# Copy package files
COPY package.json package-lock.json* ./

# Install only production dependencies
RUN --mount=type=cache,target=/root/.npm \
    npm ci --only=production && npm cache clean --force

# Copy built app from builder
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/node_modules ./node_modules

RUN chown -R node:node /app
USER node

EXPOSE 3000
CMD ["npm", "start"]

# ============================================================================
# FINAL STAGE: Select dev or prod based on build argument
# ============================================================================
FROM ${TARGET}
