# Docker Deployment Guide

## Production-Ready Setup for 1000+ Concurrent Requests

### Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│               Nginx Load Balancer                    │
│              (handles SSL/TLS, routing)              │
└────────────────┬────────────────────────────────────┘
                 │
   ┌─────────────┼──────────────┐
   │             │              │
┌──▼──┐      ┌──▼──┐      ┌──▼──┐
│ API │      │ API │  ... │ API │  (4+ instances)
│ :8k │      │ :8k │      │ :8k │
└──┬──┘      └──┬──┘      └──┬──┘
   │             │            │
   └─────────────┼────────────┘
                 │
   ┌─────────────┼─────────────┐
   │             │             │
┌──▼──────┐  ┌──▼──────┐  ┌──▼──────┐
│PostgreSQL   │ Redis   │  │ Workers │  (Celery)
│(async)  │  │(cache)  │  │ (4+)    │
└─────────┘  └─────────┘  └─────────┘
```

### System Requirements

- **Docker & Docker Compose** (v20+)
- **Minimum Hardware**:
  - CPU: 4 cores (for 1000 concurrent requests)
  - RAM: 8GB (or use Redis for OOM prevention)
  - Storage: 20GB (for logs, DB snapshots)

### Quick Start

#### 1. Clone and Setup

```bash
cd resume-screening-candidate-ranking
cp .env.example .env
```

#### 2. Configure `.env` for Production

```env
ENVIRONMENT=production
DATABASE_URL=postgresql+asyncpg://admin:secure_password@db:5432/resume_platform
REDIS_URL=redis://redis:6379/0
GEMINI_API_KEY=sk-xxxxx
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
NOTIFICATION_FROM_EMAIL=platform@company.com
```

#### 3. Run Setup Script

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

**Windows:**
```cmd
setup.bat
```

Or manually:
```bash
docker-compose build
docker-compose up -d
```

### Scaling for 1000+ Concurrent Requests

#### Option 1: Scale Horizontally (Recommended)

```bash
docker-compose up -d --scale api=4 --scale worker=4
```

This spins up:
- 4 API instances (handled by Nginx load balancer)
- 4 Celery workers (for async tasks)
- 1 PostgreSQL (handles concurrent connections)
- 1 Redis (caches, task queue)

#### Option 2: Docker Swarm Mode

```bash
docker swarm init
docker stack deploy -c docker-compose.yml resume-platform
```

#### Option 3: Kubernetes Deployment

Use the provided `k8s/` manifests (generated from compose):
```bash
docker-compose convert > k8s-stack.yaml
kubectl apply -f k8s-stack.yaml
```

### Performance Tuning

#### PostgreSQL Connection Pooling

Edit `docker-compose.yml`:
```yaml
api:
  environment:
    DATABASE_URL: postgresql+asyncpg://admin:pwd@db:5432/resume_platform?min_size=5&max_size=20
```

#### Nginx Worker Tuning

Edit `nginx.conf`:
```nginx
worker_processes auto;
events {
    worker_connections 4096;  # Increase for higher load
    use epoll;
}
```

#### Celery Worker Concurrency

```bash
docker-compose run worker celery -A app.tasks.celery_app worker --concurrency=8
```

#### Redis Memory Management

Add to `docker-compose.yml`:
```yaml
redis:
  command: redis-server --maxmemory 2gb --maxmemory-policy allkeys-lru
```

### API Endpoints & Testing

#### Health Check
```bash
curl http://localhost/api/v1/system/health
```

#### Upload Resume
```bash
curl -X POST \
  -H "X-User-Id: user-123" \
  -F "file=@resume.pdf" \
  http://localhost/api/v1/resumes/upload
```

#### Run Matching
```bash
curl -X POST \
  -H "X-User-Id: user-123" \
  -H "Content-Type: application/json" \
  -d '{"job_id": "job-uuid", "candidate_ids": ["candidate-uuid"]}' \
  http://localhost/api/v1/match/run
```

#### WebSocket Notifications
```bash
wscat -c ws://localhost/api/v1/ws/notifications/user-123
```

### Monitoring & Logging

#### View Container Logs

```bash
# API logs
docker-compose logs -f api

# Worker logs
docker-compose logs -f worker

# Database logs
docker-compose logs -f db

# All logs
docker-compose logs -f
```

#### Check Resource Usage

```bash
docker stats
```

#### Monitor Performance

```bash
docker-compose exec api python -c "
import psutil
print(f'CPU: {psutil.cpu_percent()}%')
print(f'Memory: {psutil.virtual_memory().percent}%')
"
```

### Running Tests

```bash
# Inside container
docker-compose exec api pytest -v

# Or locally
pytest app/tests/
```

### Database Migrations

```bash
docker-compose exec api alembic upgrade head
docker-compose exec api alembic revision --autogenerate -m "description"
```

### Backup & Recovery

#### Backup Database

```bash
docker-compose exec db pg_dump -U admin resume_platform > backup.sql
```

#### Restore Database

```bash
docker-compose exec -T db psql -U admin resume_platform < backup.sql
```

#### Backup Redis

```bash
docker-compose exec redis redis-cli BGSAVE
docker cp $(docker-compose ps -q redis):/data/dump.rdb ./redis-backup.rdb
```

### Security Best Practices

1. **Use strong PostgreSQL password**:
   ```env
   POSTGRES_PASSWORD=use_a_strong_random_password
   ```

2. **Enable SSL for Nginx**:
   ```bash
   # Generate self-signed certificate
   openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
     -keyout ssl/key.pem -out ssl/cert.pem
   ```

3. **Use secrets management** (Docker Secrets / HashiCorp Vault):
   ```bash
   echo "secret_value" | docker secret create api_key -
   ```

4. **Enable authentication** on Redis:
   ```yaml
   redis:
     command: redis-server --requirepass ${REDIS_PASSWORD}
   ```

5. **Rate Limiting** in Nginx:
   ```nginx
   limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/s;
   limit_req zone=api_limit burst=200 nodelay;
   ```

### Troubleshooting

#### API not responding

```bash
docker-compose ps
docker-compose logs api
```

#### Database connection issues

```bash
docker-compose exec db psql -U admin -d resume_platform -c "SELECT 1;"
```

#### Redis connectivity

```bash
docker-compose exec redis redis-cli ping
```

#### Worker task failures

```bash
docker-compose exec worker celery -A app.tasks.celery_app inspect active
```

#### OOM (Out of Memory)

```bash
# Increase Docker memory limit
docker update --memory 4g $(docker-compose ps -q api)

# Or scale down replicas
docker-compose up -d --scale api=2
```

### Production Checklist

- [ ] Update `.env` with real credentials
- [ ] Set `ENVIRONMENT=production`
- [ ] Enable SSL certificates
- [ ] Configure SMTP for email notifications
- [ ] Set Nginx rate limiting
- [ ] Enable database backups (cron job)
- [ ] Set up monitoring (Prometheus + Grafana)
- [ ] Configure log aggregation (ELK Stack)
- [ ] Enable database connection pooling
- [ ] Tune worker concurrency based on load
- [ ] Set Redis maxmemory policy
- [ ] Enable Nginx gzip compression
- [ ] Test all APIs with load testing tool (k6, JMeter)

### Load Testing (1000 concurrent requests)

Using **k6**:

```bash
docker run --rm -i grafana/k6 run - < load-test.js
```

Create `load-test.js`:
```javascript
import http from 'k6/http';
import { check } from 'k6';

export let options = {
  stages: [
    { duration: '30s', target: 100 },
    { duration: '1m30s', target: 1000 },
    { duration: '20s', target: 0 },
  ],
};

export default function() {
  let response = http.get('http://localhost/api/v1/system/health');
  check(response, {
    'status is 200': (r) => r.status === 200,
  });
}
```

### Support & Documentation

- **API Docs**: http://localhost/docs
- **Postman Collection**: `postman/ai-resume-platform.postman_collection.json`
- **Issues**: File issues on GitHub
- **Email**: support@platform.local
