# 📚 Documentation Index

Welcome to the **AI Resume Screening & Candidate Ranking Platform**! This document will guide you to the right resource for your needs.

## 🚀 Quick Start (Choose Your Path)

### ⏱️ "I have 5 minutes"
→ **[QUICK_START.md](QUICK_START.md)** - Get the platform running instantly with Docker

### 📖 "I need complete documentation"
→ **[README.md](README.md)** - Full technical documentation, architecture, API reference

### 🏭 "I need to deploy to production"
→ **[DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)** - Scaling guide for 1000+ concurrent requests

### ✅ "I need to verify everything is complete"
→ **[IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md)** - Complete feature checklist & status

### 📋 "I want a summary of what was built"
→ **[DEPLOYMENT_SUMMARY.md](DEPLOYMENT_SUMMARY.md)** - Executive summary with architecture & next steps

---

## 📂 Key Files Reference

### Configuration & Setup
| File | Purpose |
|------|---------|
| `.env.example` | Configuration template (copy to `.env` and edit) |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Builds the API container image |
| `docker-compose.yml` | Orchestrates full stack (API, DB, Redis, Workers, Nginx) |
| `nginx.conf` | Nginx load balancer configuration |

### Documentation
| File | Purpose |
|------|---------|
| `QUICK_START.md` | 5-minute setup guide |
| `DOCKER_DEPLOYMENT.md` | Production scaling & optimization |
| `DEPLOYMENT_SUMMARY.md` | Project summary & architecture |
| `IMPLEMENTATION_CHECKLIST.md` | Feature checklist (this index) |
| `README.md` | Full technical documentation |

### Application Code
| Directory | Purpose |
|-----------|---------|
| `app/api/v1/routes/` | All API endpoints |
| `app/core/` | Configuration, logging, security, database |
| `app/services/` | Business logic (resume, job, matching, notifications) |
| `app/models/` | SQLAlchemy ORM entities |
| `app/tasks/` | Celery async tasks |
| `app/tests/` | Integration tests |

### API Testing
| File | Purpose |
|------|---------|
| `postman/ai-resume-platform.postman_collection.json` | Ready-to-use Postman requests |

### Scripts
| File | Platform | Purpose |
|------|----------|---------|
| `setup.sh` | Linux/macOS | Quick setup script |
| `setup.bat` | Windows | Quick setup script |
| `entrypoint.sh` | Docker | Container startup |

---

## 🎯 Common Tasks

### "I want to start the platform locally"
```bash
cp .env.example .env
# Edit .env with your GEMINI_API_KEY
docker-compose up -d
curl http://localhost/api/v1/system/health
```
→ See [QUICK_START.md](QUICK_START.md)

### "I want to run the API without Docker"
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
→ See [README.md](README.md#run-locally-no-docker)

### "I want to scale to handle 1000+ concurrent requests"
```bash
docker-compose up -d --scale api=4 --scale worker=4
```
→ See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)

### "I want to run the test suite"
```bash
docker-compose exec api pytest app/tests/ -v
```
→ See [README.md](README.md#testing)

### "I want to import the API into Postman"
1. Open Postman
2. Click "Import"
3. Select `postman/ai-resume-platform.postman_collection.json`
4. Set `X-User-Id` header
5. Run requests

→ See [QUICK_START.md](QUICK_START.md#step-6-view-in-postman)

### "I want to understand the architecture"
→ See [DEPLOYMENT_SUMMARY.md](DEPLOYMENT_SUMMARY.md#project-structure)

### "I want to see all implemented features"
→ See [IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md)

---

## 🏗️ Architecture at a Glance

```
Users (1000+)
    ↓
Nginx Load Balancer (port 80)
    ↓
API Instances (4+, FastAPI)
    ↓
Database (PostgreSQL)
    ↓
Cache (Redis)
    ↓
Workers (Celery, 4+)
```

**Key Capabilities:**
- Async resume/job processing
- ML-based ranking (TF-IDF + weighted scoring)
- GenAI feedback (Google Gemini)
- Real-time notifications (WebSocket)
- Email & webhook delivery
- Multi-tenant isolation
- Horizontal scalability

→ Full architecture details in [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md#architecture-overview)

---

## 📊 API Quick Reference

### Core Endpoints
```
POST   /api/v1/resumes/upload              # Upload resume
POST   /api/v1/job/upload                  # Upload job description
POST   /api/v1/match/run                   # Run matching
GET    /api/v1/match/candidates            # List ranked candidates
POST   /api/v1/genai/resume-feedback       # Get suggestions
```

### Notifications
```
GET    /api/v1/notifications/list          # List notifications
PUT    /api/v1/notifications/preferences   # Update preferences
WS     /api/v1/ws/notifications/{user_id}  # Real-time updates
```

**All endpoints require `X-User-Id` header**

→ Full API reference in [README.md](README.md#api-reference)

---

## 🔧 Configuration

Key environment variables:

```env
DATABASE_URL=postgresql+asyncpg://...        # Database connection
REDIS_URL=redis://redis:6379/0               # Cache & task queue
GEMINI_API_KEY=your-api-key                  # Google Gemini
WEIGHT_SKILL=0.4                             # Scoring weights
WEIGHT_EXPERIENCE=0.3
WEIGHT_EDUCATION=0.1
WEIGHT_KEYWORD=0.2
SMTP_HOST=smtp.gmail.com                     # Email notifications
SMTP_USER=your-email@gmail.com
NOTIFICATION_FROM_EMAIL=noreply@platform...
```

→ Complete config details in [README.md](README.md#configuration)

---

## 🧪 Testing

```bash
# Run all tests
pytest app/tests/ -v

# Inside Docker
docker-compose exec api pytest -v

# Specific test
pytest app/tests/test_integration.py::test_full_flow -v
```

**What's tested:**
- Health checks
- Resume/job upload
- Matching & ranking
- GenAI feedback
- Notifications
- WebSocket connections

---

## 🚨 Troubleshooting

### Services won't start?
```bash
docker-compose logs              # View logs
docker-compose down -v           # Clean up
docker-compose up -d --build     # Rebuild
```

### API not responding?
```bash
docker-compose ps                # Check service status
curl http://localhost:8000/docs  # Try Swagger UI
```

### Database connection error?
```bash
docker-compose exec db psql -U admin -d resume_platform -c "SELECT 1;"
```

→ Full troubleshooting guide in [README.md](README.md#troubleshooting)

---

## 📈 Performance & Scaling

### For Development
- Single API instance
- SQLite database
- In-memory task queue

### For Production (100+ RPS)
- 2 API instances
- PostgreSQL
- Redis + Celery (1 worker)

### For High Load (1000+ RPS)
- 4+ API instances
- PostgreSQL with connection pooling
- Redis + Celery (4+ workers)
- Nginx load balancer
- Database tuning

→ Scaling guide in [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)

---

## 🔐 Security Considerations

- Multi-tenant isolation via `X-User-Id` header
- Database-level access control
- Input validation (Pydantic)
- Rate limiting (Nginx)
- CORS configuration
- Password security for SMTP

→ Security details in [README.md](README.md#security)

---

## 📚 Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | FastAPI (Python 3.10+) |
| Database | PostgreSQL + SQLAlchemy |
| Cache | Redis |
| Task Queue | Celery |
| Load Balancer | Nginx |
| Container | Docker + Compose |
| NLP | scikit-learn (TF-IDF) |
| GenAI | Google Gemini (API) |
| WebSocket | FastAPI WebSocket |
| Testing | pytest + asyncio |

→ Complete stack details in [README.md](README.md#stack)

---

## 🤝 Contributing & Extending

### To add a new API endpoint
1. Create route in `app/api/v1/routes/`
2. Add schema in `app/schemas/`
3. Add service logic in `app/services/`
4. Add tests in `app/tests/`

### To add notification channel
1. Extend `NotificationChannelEnum` in `app/models/notifications.py`
2. Add delivery logic in `app/services/notification_service.py`
3. Add Celery task in `app/tasks/notification_tasks.py`

### To add matching criteria
1. Update scoring in `app/ml/ranking/ranker.py`
2. Add weight in `app/core/config.py`
3. Update tests in `app/tests/`

---

## ❓ FAQ

**Q: How do I get my Gemini API key?**
A: Free tier at [Google AI Studio](https://makersuite.google.com/app/apikey)

**Q: Can I use SQLite in production?**
A: Not recommended. Use PostgreSQL with connection pooling for production.

**Q: How do I scale to 1000+ requests?**
A: `docker-compose up -d --scale api=4 --scale worker=4` and tune PostgreSQL.

**Q: Can I use this without Docker?**
A: Yes! See [README.md](README.md#run-locally-no-docker) for local setup.

**Q: How do I monitor the system?**
A: Use `docker stats` and `docker-compose logs -f`. Add Prometheus for production.

---

## 📞 Support

- **Documentation**: Start with [README.md](README.md)
- **Quick Start**: [QUICK_START.md](QUICK_START.md)
- **Deployment**: [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)
- **Issues**: File GitHub issues
- **Email**: support@platform.local

---

## 🎯 Next Steps

### For First-Time Users
1. Read [QUICK_START.md](QUICK_START.md)
2. Run `docker-compose up -d`
3. Test with Postman collection
4. Read [README.md](README.md) for details

### For Developers
1. Review [README.md](README.md) architecture
2. Explore `app/` directory
3. Read [app/tests/](app/tests/) for examples
4. Extend with custom logic

### For DevOps/SRE
1. Read [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)
2. Configure `.env` for your environment
3. Set up monitoring & logging
4. Plan scaling strategy

### For Operations
1. Review [IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md)
2. Use [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) production checklist
3. Set up backups & monitoring
4. Plan disaster recovery

---

## 📝 Document Legend

| Icon | Meaning |
|------|---------|
| 🚀 | Quick start / Getting started |
| 📖 | Full documentation |
| 🏭 | Production deployment |
| ✅ | Checklist / Verification |
| 📊 | Summary / Overview |
| 🔧 | Configuration |
| 🧪 | Testing |
| 🔐 | Security |
| 📈 | Performance / Scaling |
| ❓ | FAQ / Help |

---

**Last Updated**: January 24, 2026  
**Version**: 1.0.0-production  
**Status**: ✅ Ready for Deployment

Start with [QUICK_START.md](QUICK_START.md) or jump to what you need above! 🎉
