# URL Shortener

A simple, secure, and well-structured URL shortening service built with **FastAPI** (backend) and **React** (frontend). Perfect for learning full-stack development with modern best practices.

## Features

- **Shorten URLs** - Convert long URLs into short, shareable links
- **Secret Keys** - Secure secret keys for each shortened URL
- **Security First** - CORS protection, cryptographically secure keys
- **Comprehensive Logging** - Track all operations for debugging and monitoring
- **Environment Configuration** - Fully configurable via environment variables
- **Production Ready** - Proper error handling, validation, and best practices
- **Dockerized** - Easy deployment with Docker Compose
- **API Versioning** - `/api/v1/` endpoints for future compatibility  

---

## Quick Start

### Prerequisites

- **Docker & Docker Compose** (Recommended)
- OR **Python 3.11+** & **Node 18+** (For local development)

### Using Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd url-shortener

# Start all services
docker-compose up --build
```

**Access the application:**

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost | Web UI |
| Backend API | http://localhost:8000 | API Server |
| API Docs | http://localhost:8000/api/docs | Interactive Swagger UI (dev only) |

### Local Development Setup

#### Backend

```bash
cd backend
python -m venv env

# On macOS/Linux:
source env/bin/activate

# On Windows:
env\Scripts\activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs on: **http://localhost:8000**

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on: **http://localhost:5173**

---

## Environment Variables

Create a `.env` file in the root directory:

```env
# ===== BACKEND CONFIGURATION =====
ENVIRONMENT=development
BASE_URL=http://localhost:8000
ALLOWED_ORIGINS=http://localhost,http://127.0.0.1
DATABASE_URL=sqlite:////app/data/shortener.db
LOG_LEVEL=INFO

# ===== FRONTEND CONFIGURATION =====
VITE_API_URL=http://localhost:8000
```

### Configuration for Production

```env
# Backend
ENVIRONMENT=production
BASE_URL=https://yourdomain.com
ALLOWED_ORIGINS=https://yourdomain.com
DATABASE_URL=postgresql://user:password@localhost/urlshortener
LOG_LEVEL=WARNING

# Frontend
VITE_API_URL=https://yourdomain.com
```

### Environment Variables Explained

| Variable | Purpose | Example |
|----------|---------|---------|
| `ENVIRONMENT` | App mode (development/production) | `development` |
| `BASE_URL` | Base URL for shortened links | `https://yourdomain.com` |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins | `https://yourdomain.com` |
| `DATABASE_URL` | Database connection string | `sqlite:////app/data/shortener.db` |
| `LOG_LEVEL` | Logging verbosity | `INFO`, `DEBUG`, `WARNING` |
| `VITE_API_URL` | Frontend API endpoint | `https://yourdomain.com` |

---

## API Endpoints

### 1. Shorten URL

**Request:**
```http
POST /api/v1/shorten
Content-Type: application/json

{
  "target_url": "https://example.com/very/long/url/that/you/want/to/shorten"
}
```

**Response (200 OK):**
```json
{
  "short_url": "http://localhost:8000/abc123",
  "message": "Your short url is ready!"
}
```

**Errors:**
- `400`: Invalid URL format or URL too long (max 2048 chars)
- `500`: Server error

---

### 2. Redirect to Original URL

**Request:**
```http
GET /{short_key}
```

**Response:**
- `301`: Redirects to the original URL

**Errors:**
- `404`: Short key not found
- `500`: Server error

---

### 3. Health Check

**Request:**
```http
GET /
```

**Response:**
```json
{
  "message": "URL Shortener API",
  "status": "active",
  "version": "1.0.0",
  "environment": "development"
}
```

---

## Project Structure

```
url-shortener/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py         # FastAPI app, routes, and logging
│   │   ├── database.py     # SQLAlchemy configuration
│   │   ├── models.py       # Database models
│   │   ├── schemas.py      # Pydantic request/response schemas
│   │   ├── utils.py         # Database operations with logging
│   │   └── __pycache__/
│   ├── data/               # SQLite database (auto-created)
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Backend container image
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main React component
│   │   ├── App.css         # Application styles
│   │   ├── api.js          # API client with error handling
│   │   └── main.jsx        # React entry point
│   ├── package.json        # npm dependencies
│   ├── vite.config.js      # Vite build configuration
│   ├── nginx.conf          # Nginx web server config
│   └── Dockerfile          # Frontend container image
│
├── docker-compose.yml      # Docker Compose orchestration
├── .env                    # Environment variables (create from .env.example)
├── .env.example            # Example environment variables
└── README.md               # This file
```

---

## Security Features

### Implemented

- **CORS Protection** - Only allowed origins can access the API
- **Cryptographic Keys** - Using Python's `secrets` module for key generation
- **URL Validation** - Whitelist validation using `validators` library
- **Secret Key Masking** - Hidden by default in the frontend UI
- **Error Handling** - Detailed logging without exposing sensitive data
- **HTTP Status Codes** - Proper codes for different error scenarios
- **Input Validation** - URL format and length validation
- **Database Safety** - Parameterized queries with SQLAlchemy ORM

### Recommended for Production

- [ ] Rate limiting (using `slowapi`)
- [ ] HTTPS/TLS enforcement
- [ ] Database encryption at rest
- [ ] API authentication tokens (OAuth2/JWT)
- [ ] Request rate limiting per IP
- [ ] Audit logging to external service
- [ ] Database migrations (using Alembic)
- [ ] Custom domain support

---

## Logging

The application logs all important operations with timestamps and severity levels:

### View Backend Logs

```bash
docker-compose logs -f url-shortener-backend
```

### Log Levels

| Level | Purpose | Visibility |
|-------|---------|-----------|
| `DEBUG` | Detailed debugging info | Development only |
| `INFO` | General informational logs | Always visible |
| `WARNING` | Warning messages | Always visible |
| `ERROR` | Error information | Always visible |
| `CRITICAL` | Critical errors | Always visible |

### Example Logs

```
2026-02-13 10:30:45 - app.main - INFO - Starting URL Shortener API - Environment: development
2026-02-13 10:30:45 - app.database - INFO - Initializing database with URL: sqlite:////app/data/shortener.db
2026-02-13 10:30:45 - app.main - INFO - CORS middleware configured - Application initialized
2026-02-13 10:30:50 - app.main - INFO - Shorten request - URL: https://example.com/...
2026-02-13 10:30:50 - app.utils - INFO - URL shortened successfully - Short key: abc123
2026-02-13 10:30:55 - app.main - INFO - Redirect success - Key: abc123 | Clicks: 1
```

---

## Technology Stack

### Backend

| Technology | Version | Purpose |
|-----------|---------|---------|
| FastAPI | 0.109.0 | Web framework |
| SQLAlchemy | 2.0.25 | ORM & database |
| Uvicorn | 0.27.0 | ASGI server |
| Pydantic | 2.5.3 | Data validation |
| Validators | 0.22.0 | URL validation |
| Python-multipart | 0.0.6 | Form data handling |

### Frontend

| Technology | Version | Purpose |
|-----------|---------|---------|
| React | 18.3.1 | UI library |
| Vite | 5.4.2 | Build tool |
| Axios | 1.7.2 | HTTP client |
| Nginx | Alpine | Web server |

### Infrastructure

| Tool | Version | Purpose |
|------|---------|---------|
| Docker | Latest | Containerization |
| Docker Compose | 3.8 | Orchestration |
| SQLite | Built-in | Database (development) |
| PostgreSQL | Optional | Database (production) |

---

## Database Schema

### URLs Table

```sql
CREATE TABLE urls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  target_url VARCHAR NOT NULL,
  short_key VARCHAR UNIQUE NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## Testing

### Manual API Testing with cURL

```bash
# Shorten a URL
curl -X POST http://localhost:8000/api/v1/shorten \
  -H "Content-Type: application/json" \
  -d '{"target_url":"https://github.com/yourusername/yourrepo"}'


# Test redirect
curl -L http://localhost:8000/abc123
```

---

## Deployment

### Docker Compose (Production)

```bash
docker-compose -f docker-compose.yml up -d
```

### Environment Variables for Production

Update `.env` with:

```env
ENVIRONMENT=production
BASE_URL=https://yourdomain.com
ALLOWED_ORIGINS=https://yourdomain.com
DATABASE_URL=postgresql://user:password@db-host/urlshortener
LOG_LEVEL=WARNING
VITE_API_URL=https://yourdomain.com
```

### Using PostgreSQL (Production)

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/urlshortener
```

Add to `docker-compose.yml`:

```yaml
db:
  image: postgres:15
  environment:
    POSTGRES_DB: urlshortener
    POSTGRES_PASSWORD: password
  volumes:
    - db_data:/var/lib/postgresql/data

volumes:
  db_data:
```

---

## Troubleshooting

### Frontend Can't Connect to Backend

1. **Check ALLOWED_ORIGINS** in `.env`
2. **Verify Backend URL** in frontend API configuration
3. **Check Docker Network** between containers

```bash
docker-compose ps  # Verify both containers are running
docker-compose logs url-shortener-backend  # Check backend logs
```

### Database Issues

```bash
# Reset database
rm -rf backend/data/shortener.db

# Check logs
docker-compose logs url-shortener-backend
```

### Port Already in Use

```bash
# Change ports in docker-compose.yml
# Or kill existing processes:
lsof -i :8000  # Find process using port 8000
kill -9 <PID>
```

---

## API Documentation

Interactive API documentation is available in development mode:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

Disabled in production for security.

---

**Created with ❤️ for learning full-stack development**
