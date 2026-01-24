# Configuration Guide

This document lists all configurable parameters in the Resume Screening Platform. All hardcoded values have been made dynamic through environment variables.

## Table of Contents
- [Application Configuration](#application-configuration)
- [Server Configuration](#server-configuration)
- [Database Configuration](#database-configuration)
- [GenAI Configuration](#genai-configuration)
- [Celery/Worker Configuration](#celeryworker-configuration)
- [Email/SMTP Configuration](#emailsmtp-configuration)
- [Matching Algorithm Weights](#matching-algorithm-weights)
- [TF-IDF Configuration](#tf-idf-configuration)
- [CORS Configuration](#cors-configuration)
- [File Upload Configuration](#file-upload-configuration)
- [Docker/Infrastructure Configuration](#dockerinfrastructure-configuration)

---

## Application Configuration

### Basic Settings
| Variable | Default | Description |
|----------|---------|-------------|
| `APP_VERSION` | `1.0.0` | Application version number |
| `ENVIRONMENT` | `dev` | Environment: `dev`, `test`, `development`, or `production` |
| `LOG_LEVEL` | `INFO` | Logging level: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |

---

## Server Configuration

### Uvicorn Server
| Variable | Default | Description |
|----------|---------|-------------|
| `SERVER_HOST` | `0.0.0.0` | Host to bind the server to |
| `SERVER_PORT` | `8000` | Port to run the server on |
| `SERVER_RELOAD` | `true` | Enable auto-reload on code changes (dev only) |

---

## Database Configuration

### PostgreSQL/SQLite
| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./data/app.db` | Database connection string |
| `POSTGRES_DB` | `resume_platform` | PostgreSQL database name |
| `POSTGRES_USER` | `admin` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `password` | PostgreSQL password |

### Redis
| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string for Celery broker/backend |

---

## GenAI Configuration

### Google Gemini API
| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | `` | Your Google Gemini API key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model name (auto-prefixed with `models/`) |
| `GEMINI_API_BASE_URL` | `https://generativelanguage.googleapis.com/v1beta` | Gemini API base URL |
| `GEMINI_TIMEOUT_SECONDS` | `30` | Request timeout in seconds |
| `GEMINI_MAX_RETRIES` | `2` | Maximum number of retry attempts |

**Supported Models:**
- `gemini-2.5-flash` (recommended, free tier)
- `gemini-2.0-flash`
- `gemini-flash-latest`
- `gemini-2.5-pro`
- `gemini-2.0-flash-001`

---

## Celery/Worker Configuration

### Task Processing
| Variable | Default | Description |
|----------|---------|-------------|
| `CELERY_TASK_TIME_LIMIT` | `1800` | Hard time limit for tasks (seconds, 30 min) |
| `CELERY_TASK_SOFT_TIME_LIMIT` | `1500` | Soft time limit for tasks (seconds, 25 min) |
| `CELERY_TIMEZONE` | `UTC` | Timezone for task scheduling |

---

## Email/SMTP Configuration

### Email Notifications
| Variable | Default | Description |
|----------|---------|-------------|
| `SMTP_HOST` | `` | SMTP server hostname |
| `SMTP_PORT` | `587` | SMTP server port (587 for TLS, 465 for SSL) |
| `SMTP_USER` | `` | SMTP authentication username |
| `SMTP_PASSWORD` | `` | SMTP authentication password |
| `NOTIFICATION_FROM_EMAIL` | `noreply@platform.local` | From address for notification emails |

---

## Matching Algorithm Weights

### Scoring Weights (must sum to 1.0)
| Variable | Default | Description |
|----------|---------|-------------|
| `WEIGHT_SKILL` | `0.4` | Weight for skill matching (40%) |
| `WEIGHT_EXPERIENCE` | `0.3` | Weight for experience matching (30%) |
| `WEIGHT_EDUCATION` | `0.1` | Weight for education matching (10%) |
| `WEIGHT_KEYWORD` | `0.2` | Weight for keyword matching (20%) |

---

## TF-IDF Configuration

### Text Vectorization
| Variable | Default | Description |
|----------|---------|-------------|
| `TFIDF_MAX_FEATURES` | `5000` | Maximum number of features/vocabulary size |
| `TFIDF_MIN_DF` | `1` | Minimum document frequency (ignore rare terms) |
| `TFIDF_MAX_DF` | `0.85` | Maximum document frequency (ignore common terms, as fraction) |

---

## CORS Configuration

### Cross-Origin Resource Sharing
| Variable | Default | Description |
|----------|---------|-------------|
| `CORS_ORIGINS` | `*` | Allowed origins (comma-separated list or `*` for all) |
| `CORS_ALLOW_CREDENTIALS` | `true` | Allow credentials in requests |
| `CORS_ALLOW_METHODS` | `*` | Allowed HTTP methods (comma-separated or `*`) |
| `CORS_ALLOW_HEADERS` | `*` | Allowed HTTP headers (comma-separated or `*`) |

**Example for multiple origins:**
```env
CORS_ORIGINS=https://example.com,https://app.example.com,http://localhost:3000
```

---

## File Upload Configuration

### Upload Restrictions
| Variable | Default | Description |
|----------|---------|-------------|
| `MAX_UPLOAD_SIZE_MB` | `10` | Maximum file upload size in MB |
| `ALLOWED_FILE_EXTENSIONS` | `.pdf,.docx,.doc,.txt` | Comma-separated list of allowed file extensions |

---

## Docker/Infrastructure Configuration

### Docker Compose Defaults
These are configured in `docker-compose.yml` but can be overridden:

#### Database Service
- Image: `postgres:16-alpine`
- Port: `5432`
- Health check interval: `10s`
- Health check timeout: `5s`
- Health check retries: `5`

#### Redis Service
- Image: `redis:7-alpine`
- Port: `6379`
- Health check interval: `10s`
- Health check timeout: `5s`
- Health check retries: `5`

#### API Service
- Port: `8000`
- Health check interval: `10s`
- Health check timeout: `5s`
- Health check retries: `5`

#### Worker Services
- Concurrency: `4` (workers per container)
- Command: `celery -A app.tasks.celery worker --loglevel=info --concurrency=4`

#### Nginx Service
- HTTP Port: `80`
- HTTPS Port: `443`
- Worker connections: `2048`
- Keepalive timeout: `65s`
- Client max body size: `100M`
- Proxy read timeout: `300s`
- Proxy connect timeout: `75s`
- WebSocket read timeout: `86400s` (24 hours)

---

## Configuration Files

### Primary Configuration Files
1. **`.env`** - Main environment variables file (not committed to git)
2. **`app/core/config.py`** - Pydantic Settings class that loads and validates configuration
3. **`docker-compose.yml`** - Docker service definitions with environment variable defaults
4. **`nginx.conf`** - Nginx reverse proxy configuration

### Configuration Priority
1. Environment variables (highest priority)
2. `.env` file
3. Default values in `config.py`

---

## Usage Examples

### Local Development
```bash
# Create .env file
cp .env.example .env

# Edit .env with your settings
nano .env

# Run locally
python -m app.main
```

### Docker Development
```bash
# All settings from .env are automatically loaded
docker compose up -d
```

### Production Deployment
```bash
# Set environment variables in your deployment platform
# Or use a production .env file
export ENVIRONMENT=production
export LOG_LEVEL=WARNING
export DATABASE_URL=postgresql+asyncpg://user:pass@prod-db:5432/db
export GEMINI_API_KEY=your-production-key

docker compose -f docker-compose.prod.yml up -d
```

---

## Best Practices

1. **Never commit `.env` files** - Use `.env.example` as a template
2. **Use strong passwords** - Especially for production databases
3. **Rotate API keys** - Regularly update API keys and credentials
4. **Adjust weights for your use case** - Fine-tune matching algorithm weights based on your hiring criteria
5. **Monitor resource usage** - Adjust Celery concurrency and timeouts based on workload
6. **Enable TLS in production** - Use SSL certificates for HTTPS
7. **Restrict CORS in production** - Replace `CORS_ORIGINS=*` with specific domains
8. **Set appropriate file upload limits** - Balance functionality with security
9. **Use environment-specific configs** - Separate dev, staging, and production configurations
10. **Validate configuration on startup** - The Pydantic Settings class automatically validates all settings

---

## Troubleshooting

### Configuration Not Loading
1. Check `.env` file exists in project root
2. Verify environment variable names match exactly (case-sensitive)
3. Check Pydantic validation errors in logs
4. Ensure no spaces around `=` in `.env` file

### Database Connection Issues
1. Verify `DATABASE_URL` format matches your database type
2. Check database service is running and healthy
3. Confirm network connectivity between services
4. Validate credentials are correct

### GenAI Not Working
1. Verify `GEMINI_API_KEY` is set and valid
2. Check model name is in the supported list
3. Ensure `GEMINI_API_BASE_URL` is accessible
4. Review logs for specific API error messages
5. Test with `models/gemini-2.5-flash` (free tier)

### Worker/Celery Issues
1. Verify Redis is running and accessible
2. Check `REDIS_URL` connection string
3. Adjust task time limits if tasks are timing out
4. Review worker logs for errors
5. Ensure sufficient concurrency for workload

---

## Security Considerations

### Sensitive Configuration
The following variables contain sensitive information and should be protected:
- `GEMINI_API_KEY`
- `SMTP_PASSWORD`
- `POSTGRES_PASSWORD`
- `DATABASE_URL` (contains password)

### Recommendations
1. Use secret management systems in production (AWS Secrets Manager, Azure Key Vault, etc.)
2. Rotate credentials regularly
3. Use read-only database users where appropriate
4. Enable authentication on Redis in production
5. Use environment-specific API keys
6. Implement rate limiting for API endpoints
7. Monitor API usage and costs

---

## Migration from Hardcoded Values

All previously hardcoded values have been migrated to configuration:

| Location | Old Hardcoded Value | New Environment Variable |
|----------|---------------------|--------------------------|
| `app/main.py` | version="1.0.0" | `APP_VERSION` |
| `app/main.py` | host="0.0.0.0", port=8000 | `SERVER_HOST`, `SERVER_PORT` |
| `app/main.py` | allow_origins=["*"] | `CORS_ORIGINS` |
| `app/tasks/celery.py` | timezone="UTC" | `CELERY_TIMEZONE` |
| `app/tasks/celery.py` | task_time_limit=30*60 | `CELERY_TASK_TIME_LIMIT` |
| `app/genai/gemini_client.py` | Base URL hardcoded | `GEMINI_API_BASE_URL` |
| `nginx.conf` | client_max_body_size 100M | Documented (templatable) |
| `nginx.conf` | keepalive_timeout 65 | Documented (templatable) |

---

## Support

For issues or questions about configuration:
1. Check this documentation first
2. Review logs for validation errors
3. Verify `.env` file syntax
4. Test with default values first
5. Open an issue on GitHub with configuration details (redact sensitive info)
