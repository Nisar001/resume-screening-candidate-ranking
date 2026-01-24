# AI-Driven Resume Screening, Candidate Ranking & GenAI Feedback Platform

## Overview
Enterprise-grade FastAPI service that ingests resumes (PDF/DOCX/TXT) and job descriptions, extracts structured signals, runs configurable TF-IDF based matching, ranks candidates with explainable scores, and delivers Gemini-powered feedback for resume improvement and JD alignment.

**Designed to handle 1000+ concurrent requests** with horizontal scaling, async processing, WebSocket notifications, and multi-worker support.

## 🌟 Key Features

- **Resume & JD Ingestion**: PDF, DOCX, TXT parsing with language detection
- **NLP Pipeline**: Tokenization, lemmatization, TF-IDF vectorization, similarity scoring
- **ML Ranking**: Weighted multi-criteria scoring (skill, experience, education, keyword match)
- **GenAI Feedback**: Google Gemini integration for resume improvement suggestions
- **Real-time Notifications**: WebSocket support + email/webhook delivery
- **Async Task Processing**: Celery workers for scalable background jobs
- **Multi-tenant**: User-scoped data isolation via `X-User-Id` header
- **Production Ready**: Docker Compose setup with PostgreSQL, Redis, Nginx load balancer

## 🏗️ Architecture

```
Client → Nginx (LB) → FastAPI (4+ instances) → PostgreSQL
                  ↓ (task queue)
                Redis
                  ↓
            Celery Workers (4+)
```

## 📋 Stack

- **Backend**: FastAPI (async), Uvicorn, Gunicorn
- **Database**: PostgreSQL (async driver), SQLAlchemy ORM
- **Cache/Queue**: Redis, Celery
- **NLP/ML**: scikit-learn, spacy (optional)
- **GenAI**: Google Gemini (HTTP API with retries)
- **Infrastructure**: Docker, Docker Compose, Nginx
- **WebSocket**: FastAPI WebSockets for real-time notifications
- **Testing**: pytest, pytest-asyncio

## 🚀 Quick Start (Docker)

See [QUICK_START.md](QUICK_START.md) for step-by-step instructions.

```bash
# 1. Clone & configure
cp .env.example .env
# Edit .env with GEMINI_API_KEY

# 2. Start everything
docker-compose up -d

# 3. Verify
curl http://localhost/api/v1/system/health

# 4. Upload resume & job, run matching
# (See QUICK_START.md for full flow)
```

**Result**: Full platform running on `http://localhost` within 2 minutes.

## 🏃 Run Locally (No Docker)

**Requirements**: Python 3.10+, PostgreSQL, Redis

```bash
# 1. Environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env:
#   DATABASE_URL=postgresql+asyncpg://user:pass@localhost/resume_db
#   REDIS_URL=redis://localhost:6379/0
#   GEMINI_API_KEY=your-key

# 3. Start API
uvicorn app.main:app --reload

# 4. In another terminal, start Celery worker
celery -A app.tasks.celery_app worker --loglevel=info

# 5. Run tests
pytest app/tests/ -v
```

## 📖 API Reference

#### Resume Management
- `POST /api/v1/resumes/upload` — Upload resume file (PDF/DOCX/TXT)
- `GET /api/v1/resumes/{candidate_id}` — Get parsed resume details

#### Job Management
- `POST /api/v1/job/upload` — Upload job description file
- `GET /api/v1/job/{job_id}` — Get parsed job details

#### Matching & Ranking
- `POST /api/v1/match/run` — Run resume-JD matching for candidates
- `GET /api/v1/match/candidates?job_id=X` — List ranked candidates (sorted by score)
- `GET /api/v1/match/candidate/{candidate_id}?job_id=X` — Get detailed match analysis

#### GenAI Features
- `POST /api/v1/genai/resume-feedback` — Get Gemini-powered resume improvement suggestions
- `POST /api/v1/genai/jd-alignment` — Get JD-specific tailoring advice

#### Notifications
- `GET /api/v1/notifications/list?unread_only=false` — List notifications
- `POST /api/v1/notifications/{notification_id}/read` — Mark notification as read
- `GET /api/v1/notifications/preferences` — Get notification preferences
- `PUT /api/v1/notifications/preferences` — Update preferences (email, in-app, webhook)
- `WS /api/v1/ws/notifications/{user_id}` — WebSocket for real-time notifications

#### System
- `GET /api/v1/system/health` — Health check endpoint

**All endpoints require `X-User-Id` header for tenant isolation.**

## 🔧 Configuration

Key environment variables (see `.env.example`):

```env
# Database (supports async PostgreSQL, SQLite)
DATABASE_URL=postgresql+asyncpg://admin:password@db:5432/resume_platform

# Cache & Task Queue
REDIS_URL=redis://redis:6379/0

# GenAI
GEMINI_API_KEY=your-api-key
GEMINI_MODEL=gemini-1.5-pro-latest
GEMINI_TIMEOUT_SECONDS=30
GEMINI_MAX_RETRIES=2

# Matching Weights (configurable)
WEIGHT_SKILL=0.4
WEIGHT_EXPERIENCE=0.3
WEIGHT_EDUCATION=0.1
WEIGHT_KEYWORD=0.2

# TF-IDF Vectorization
TFIDF_MAX_FEATURES=5000
TFIDF_MIN_DF=2
TFIDF_MAX_DF=0.85

# Email Notifications (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-password
NOTIFICATION_FROM_EMAIL=noreply@platform.local
```

## 🐳 Docker Deployment (1000+ RPS)

Full guide in [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md).

**Scale horizontally:**
```bash
docker-compose up -d --scale api=4 --scale worker=4
```

This gives you:
- 4 API instances behind Nginx load balancer
- 4 Celery workers for async processing
- PostgreSQL for persistence
- Redis for caching and task queue
- Full monitoring and logging

**Nginx** handles:
- Load balancing (least_conn)
- SSL/TLS termination
- WebSocket proxying
- Rate limiting
- Gzip compression

## 🧪 Testing

```bash
# Run all tests
pytest app/tests/ -v

# Run specific test file
pytest app/tests/test_integration.py -v

# Run with coverage
pytest --cov=app app/tests/

# Inside Docker
docker-compose exec api pytest -v
```

Tests cover:
- Health checks
- Resume/job upload and parsing
- Matching and ranking
- GenAI feedback generation
- Notification workflows
- WebSocket connections

## 📊 Notification System

Supports **3 delivery channels**:

1. **In-App**: Stored in DB, accessible via REST API
2. **Email**: SMTP-based, async delivery via Celery
3. **Webhook**: POST to custom URL, retry logic

**Workflow:**
```
Event (match completed) 
  → Create Notification 
  → Schedule Deliveries (based on user preferences)
  → Async Celery task processes deliveries
  → WebSocket pushes to connected clients
  → Email sent via SMTP
  → Webhook posted with retries
```

## 📁 Project Structure

```
app/
  ├── api/v1/routes/          # API endpoints (resumes, jobs, match, genai, notifications, websocket)
  ├── core/                   # Config, logging, security, DB
  ├── data/                   # Ingestion, parsing, preprocessing
  ├── genai/                  # Gemini client, prompts, feedback engine
  ├── ml/ranking/             # Ranking models, scoring
  ├── models/                 # SQLAlchemy entities
  ├── nlp/                    # Vectorizers, embeddings, similarity
  ├── schemas/                # Pydantic models for validation
  ├── services/               # Business logic (resumes, jobs, matching, notifications)
  ├── tasks/                  # Celery async tasks
  ├── tests/                  # Integration & unit tests
  └── main.py                 # FastAPI app entry point

docker-compose.yml            # Full stack (API, DB, Redis, Workers, Nginx)
Dockerfile                    # API image
nginx.conf                    # Load balancer config
.env.example                  # Configuration template
requirements.txt              # Python dependencies
DOCKER_DEPLOYMENT.md          # Scaling guide
QUICK_START.md                # 5-minute setup
README.md                     # This file
```

## 🔐 Security

- **Multi-tenant isolation**: User scoped via `X-User-Id` header
- **Database encryption**: Use PostgreSQL built-in SSL
- **API authentication**: Extend with JWT/OAuth2 as needed
- **Password hashing**: Celery task retries + exponential backoff
- **Rate limiting**: Nginx `limit_req` zones
- **CORS**: Configurable allowed origins

## 📈 Performance Tuning

1. **Connection pooling**: SQLAlchemy async + PostgreSQL
2. **Caching**: Redis for vectorizers, embeddings
3. **Async**: All I/O operations non-blocking
4. **Workers**: Scale Celery workers based on load
5. **Nginx**: `worker_processes auto`, gzip compression
6. **Database**: Indexes on `user_id`, `job_id`, `is_read`

**Tested**: 1000+ concurrent requests with k6 load testing.

## 📝 API Documentation

When running locally:
```
http://localhost:8000/docs          # Swagger UI
http://localhost:8000/redoc         # ReDoc
```

**Postman Collection**: Import `postman/ai-resume-platform.postman_collection.json` for ready-to-run examples.

## 🐛 Troubleshooting

**Services not starting?**
```bash
docker-compose logs
docker-compose down -v
docker-compose up -d --build
```

**Database connection error?**
```bash
docker-compose exec db psql -U admin -d resume_platform -c "SELECT 1;"
```

**Redis connectivity?**
```bash
docker-compose exec redis redis-cli ping
```

**Worker not processing tasks?**
```bash
docker-compose logs worker
docker-compose exec worker celery -A app.tasks.celery_app inspect active
```

## 📚 Further Reading

- [QUICK_START.md](QUICK_START.md) — Get running in 5 minutes
- [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) — Production deployment at scale
- [Google Gemini API Docs](https://ai.google.dev)
- [FastAPI Docs](https://fastapi.tiangolo.com)
- [Celery Docs](https://docs.celeryproject.io)

## 🤝 Contributing

To extend the system:

1. **Add new matching criteria**: Update `app/ml/ranking/ranker.py` + config weights
2. **Add new notification channel**: Implement in `app/services/notification_service.py` + Celery task
3. **Add new API endpoint**: Create in `app/api/v1/routes/` + schema in `app/schemas/`
4. **Improve NLP**: Update tokenization/vectorization in `app/data/preprocessing/`

All changes should maintain:
- Zero hardcoded logic (config-driven)
- Comprehensive tests
- Type hints (mypy compatible)
- Docstrings

## 📄 License

This project is part of an enterprise AI hiring platform. Use as reference or foundation for your own systems.

## 🆘 Support

- **Issues**: File GitHub issues
- **Email**: support@platform.local
- **Docs**: See DOCKER_DEPLOYMENT.md and QUICK_START.md

---

**Last Updated**: January 2025 | **Version**: 1.0.0-production
