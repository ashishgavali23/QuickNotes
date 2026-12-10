# QuickNotes Nginx Reverse Proxy Dockerfile
# Lightweight Nginx for routing requests to frontend and backend

FROM nginx:alpine-slim

# Copy custom nginx configuration (replaces default)
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost/health || exit 1

CMD ["nginx", "-g", "daemon off;"]