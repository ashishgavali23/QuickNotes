# QuickNotes Frontend Dockerfile
# Multi-stage build: Stage 1 builds static assets, Stage 2 serves with Nginx

# ============================================
# Stage 1: Build the React application
# ============================================
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies (use npm ci for reproducible builds if package-lock.json exists)
RUN npm install

# Copy source code
COPY . .

# Build for production
RUN npm run build

# ============================================
# Stage 2: Serve static files with Nginx
# ============================================
FROM nginx:alpine-slim

# Copy built static assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy custom nginx configuration for SPA routing if needed
# (We will handle routing via reverse proxy or fallback)

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost/ || exit 1

CMD ["nginx", "-g", "daemon off;"]