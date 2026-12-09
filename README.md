# QuickNotes – Full-Stack Notes Management System

A professional, production-ready notes management application demonstrating modern full-stack development and DevOps practices.

## 🎯 Project Overview

QuickNotes is a simple yet complete notes management web application built with React and Flask, containerized with Docker, orchestrated with Docker Compose, reverse-proxied with Nginx, and automated with Jenkins CI/CD.

### Features
- ✅ Create, read, update, and delete notes
- 🔍 Search notes by title or content
- 📱 Responsive design for all devices
- 🔒 Secure configuration with environment variables
- 🐳 Fully containerized with Docker
- 🔄 Automated CI/CD pipeline with Jenkins
- 📊 Health monitoring endpoints

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         QUICKNOTES ARCHITECTURE                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐   │
│   │   BROWSER    │────▶│    NGINX     │────▶│   FRONTEND   │   │
│   │   (Client)   │     │  (Reverse    │     │   (React)    │   │
│   │              │     │   Proxy)     │     │   Port 80    │   │
│   └──────────────┘     └──────┬───────┘     └──────────────┘   │
│                                │                                 │
│              ┌─────────────────┼─────────────────┐              │
│              ▼                 ▼                 ▼              │
│        ┌─────────────────────────────────────────────────┐     │
│        │              DOCKER NETWORK                      │     │
│        ├─────────────────────────────────────────────────┤     │
│        │  ┌──────────┐              ┌──────────────┐     │     │
│        │  │  BACKEND │◀────────────▶│   DATABASE   │     │     │
│        │  │  (Flask) │              │   (SQLite)   │     │     │
│        │  │ Port 5000│              │  (Volume)    │     │     │
│        │  └──────────┘              └──────────────┘     │     │
│        └─────────────────────────────────────────────────┘     │
│                                                                  │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │                    CI/CD PIPELINE                         │  │
│   │  GitHub ──▶ Jenkins ──▶ Docker Build ──▶ Deploy          │  │
│   └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| **Frontend** | React | 18.2 | Modern UI framework |
| | Vite | 5.1 | Fast build tool |
| | CSS | - | Custom design system |
| **Backend** | Flask | 3.0 | Lightweight REST API |
| | Gunicorn | 21.2 | Production WSGI server |
| | SQLite | 3.x | Embedded database |
| **DevOps** | Docker | 24.x | Containerization |
| | Docker Compose | 2.x | Multi-container orchestration |
| | Nginx | 1.25 | Reverse proxy |
| | Jenkins | 2.4x | CI/CD automation |
| **Version Control** | Git + GitHub | - | Source control |

---

## 📁 Project Structure

```
QuickNotes/
├── frontend/                 # React Application
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API communication layer
│   │   ├── App.jsx           # Main app component
│   │   ├── main.jsx          # Entry point
│   │   └── App.css           # Global styles & design system
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   ├── Dockerfile
│   └── .dockerignore
├── backend/                  # Flask REST API
│   ├── app.py                # Main Flask application
│   ├── database.py           # Database operations
│   ├── models.py             # Data models
│   ├── requirements.txt      # Python dependencies
│   ├── Dockerfile
│   └── .dockerignore
├── nginx/                    # Nginx Reverse Proxy
│   ├── nginx.conf            # Nginx configuration
│   └── Dockerfile
├── docker-compose.yml        # Multi-container orchestration
├── Jenkinsfile               # CI/CD pipeline
├── .env.example              # Environment variables template
├── .gitignore
├── .dockerignore
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Docker 24.x+
- Docker Compose 2.x+
- Git

### Development Setup

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd QuickNotes

# 2. Copy environment template
cp .env.example .env
# Edit .env with your configuration

# 3. Start all services
docker-compose up -d --build

# 4. Access the application
# Frontend: http://localhost
# Backend API: http://localhost/api
# Health Check: http://localhost/api/health
```

### Development with Hot Reload

For frontend development with hot reload:

```bash
cd frontend
npm install
npm run dev  # Runs on http://localhost:3000

# In another terminal - Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py  # Runs on http://localhost:5000
```

---

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key (generate with `openssl rand -hex 32`) | Required for production |
| `FLASK_ENV` | Flask environment | `production` |
| `FLASK_DEBUG` | Enable debug mode | `false` |
| `PORT` | Backend port | `5000` |
| `DATABASE_PATH` | SQLite database path | `/app/instance/notes.db` |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost` |

---

## 🐳 Docker Details

### Multi-Stage Builds

Both frontend and backend use multi-stage Docker builds for minimal production images:

**Backend (Python)**
- Stage 1: Install dependencies in virtual environment
- Stage 2: Copy only venv and app code to slim base image
- Runs as non-root user (UID 1000)
- Uses Gunicorn with 2 workers + 4 threads

**Frontend (Node/React)**
- Stage 1: Build static assets with Vite
- Stage 2: Serve with Nginx alpine
- Optimized with gzip, caching headers

### Docker Compose Services

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Stop and remove volumes (database reset)
docker-compose down -v

# Rebuild and restart
docker-compose up -d --build
```

---

## 🔄 CI/CD Pipeline (Jenkins)

The Jenkinsfile defines a complete pipeline:

### Pipeline Stages

1. **Checkout** - Clone source from GitHub
2. **Install Dependencies** - Parallel npm & pip install
3. **Build Frontend** - `npm run build` (production build)
4. **Test Backend** - Import test + database initialization test
5. **Build Docker Images** - Parallel builds for nginx, frontend, backend
6. **Deploy** - `docker-compose up -d` (main branch only)
7. **Verify** - Health checks on all endpoints

### Triggering Pipeline

- Automatic on push to `main` branch
- Manual trigger from Jenkins UI

### Pipeline Features

- ✅ Parallel execution for speed
- ✅ Artifact archiving
- ✅ Branch protection (deploy only main)
- ✅ Post-deployment verification
- ✅ Cleanup on completion
- ✅ Timestamps & build retention

---

## 🔒 Security Practices

### Docker Security
- ✅ Non-root users in all containers
- ✅ Minimal base images (alpine/slim)
- ✅ Multi-stage builds (no build tools in production)
- ✅ `.dockerignore` files
- ✅ No secrets in images (environment variables)
- ✅ Read-only filesystem where possible

### Application Security
- ✅ CORS configuration
- ✅ Input validation on all endpoints
- ✅ SQL injection prevention (parameterized queries)
- ✅ Security headers (X-Frame-Options, CSP, etc.)
- ✅ Environment-based configuration

### Network Security
- ✅ Internal Docker network (no direct port exposure)
- ✅ Single entry point via Nginx (port 80)
- ✅ Health checks for orchestration

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/notes` | List notes (supports `?search=`, `?limit=`, `?offset=`) |
| `GET` | `/api/notes/:id` | Get single note |
| `POST` | `/api/notes` | Create note |
| `PUT` | `/api/notes/:id` | Update note |
| `DELETE` | `/api/notes/:id` | Delete note |

### Example Requests

```bash
# Create a note
curl -X POST http://localhost/api/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "My Note", "content": "Note content here"}'

# Search notes
curl "http://localhost/api/notes?search=meeting"

# Get all notes
curl http://localhost/api/notes
```

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Docker Health Checks
```bash
# All services
docker-compose ps

# Individual health
curl http://localhost/api/health
curl http://localhost/
```

---

## 📦 Deployment

### Production Deployment

1. **Prepare Environment**
   ```bash
   cp .env.example .env
   # Generate strong SECRET_KEY
   openssl rand -hex 32
   # Edit .env with production values
   ```

2. **Deploy**
   ```bash
   docker-compose up -d --build
   ```

3. **Verify**
   ```bash
   docker-compose ps
   curl http://localhost/api/health
   ```

### SSL/HTTPS (Production)

For production, add SSL termination in Nginx:

```nginx
server {
    listen 443 ssl;
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    # ... rest of config
}
```

---

## 🔍 Monitoring & Troubleshooting

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f nginx
```

### Common Issues

| Issue | Solution |
|-------|----------|
| Port 80 in use | Stop other services using port 80, or change nginx port |
| Database permission errors | Check volume permissions: `docker-compose down -v && docker-compose up` |
| Backend not connecting | Check `docker-compose logs backend` for errors |
| CORS errors | Verify `CORS_ORIGINS` in backend `.env` |

### Health Checks
```bash
# Backend
curl http://localhost/api/health

# Frontend
curl -I http://localhost/

# All containers
docker-compose ps
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

### Commit Convention
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `style:` Formatting
- `refactor:` Code restructuring
- `test:` Tests
- `chore:` Maintenance

---

## 📚 Learning Outcomes

This project demonstrates:

### Full-Stack Development
- ✅ React component architecture
- ✅ REST API design with Flask
- ✅ Database operations with SQLite
- ✅ Frontend-backend integration

### DevOps & Automation
- ✅ Multi-container Docker orchestration
- ✅ Nginx reverse proxy configuration
- ✅ CI/CD pipeline with Jenkins
- ✅ Environment-based configuration
- ✅ Health checks & monitoring

### Security & Best Practices
- ✅ Non-root containers
- ✅ Multi-stage builds
- ✅ Secrets management
- ✅ Input validation
- ✅ CORS & security headers

---

## 📄 License

MIT License - feel free to use this project for learning or as a starter template.

---

## 🙏 Acknowledgments

Built as a learning project demonstrating professional full-stack and DevOps practices.

---

**Happy Coding! 🚀**