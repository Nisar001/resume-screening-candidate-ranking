# Quick Reference: Configuration Management

## Environment Variable Quick Reference

### Application Server
```bash
# Change server port
SERVER_PORT=9000

# Enable/disable auto-reload
SERVER_RELOAD=false

# Change server host
SERVER_HOST=127.0.0.1
```

### Database
```bash
# PostgreSQL
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname

# SQLite (local)
DATABASE_URL=sqlite+aiosqlite:///./data/app.db
```

### Gemini API
```bash
# API key
GEMINI_API_KEY=your-api-key-here

# Model selection
GEMINI_MODEL=models/gemini-2.5-flash

# Custom endpoint
GEMINI_API_BASE_URL=https://your-proxy.com/v1beta

# Timeout (seconds)
GEMINI_TIMEOUT_SECONDS=60

# Retry attempts
GEMINI_MAX_RETRIES=3
```

### Celery Workers
```bash
# Task timeout (seconds)
CELERY_TASK_TIME_LIMIT=3600

# Task soft timeout
CELERY_TASK_SOFT_TIME_LIMIT=3000

# Timezone
CELERY_TIMEZONE=UTC
```

### CORS
```bash
# Origins (JSON format)
CORS_ORIGINS=["https://domain1.com", "https://domain2.com"]

# Allow credentials
CORS_ALLOW_CREDENTIALS=true

# Allowed methods
CORS_ALLOW_METHODS=["GET", "POST", "PUT", "DELETE", "OPTIONS"]

# Allowed headers
CORS_ALLOW_HEADERS=["*"]
```

### File Upload
```bash
# Max upload size in MB
MAX_UPLOAD_SIZE_MB=20

# Allowed extensions (JSON format)
ALLOWED_FILE_EXTENSIONS=[".pdf", ".docx", ".doc", ".txt"]
```

### Matching Weights
```bash
WEIGHT_SKILL=0.4
WEIGHT_EXPERIENCE=0.3
WEIGHT_EDUCATION=0.1
WEIGHT_KEYWORD=0.2
```

### Email/SMTP
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-password
NOTIFICATION_FROM_EMAIL=noreply@yourcompany.com
```

### Logging
```bash
LOG_LEVEL=INFO
# Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Environment
```bash
ENVIRONMENT=development
# Options: dev, development, test, production
```

---

## Common Configuration Scenarios

### Scenario 1: Local Development
```bash
ENVIRONMENT=development
SERVER_RELOAD=true
LOG_LEVEL=DEBUG
DATABASE_URL=sqlite+aiosqlite:///./data/app.db
REDIS_URL=redis://localhost:6379/0
CORS_ORIGINS=["*"]
```

### Scenario 2: Docker Local Testing
```bash
ENVIRONMENT=development
SERVER_RELOAD=false
DATABASE_URL=postgresql+asyncpg://admin:password@db:5432/resume_platform
REDIS_URL=redis://redis:6379/0
LOG_LEVEL=INFO
```

### Scenario 3: Production Deployment
```bash
ENVIRONMENT=production
SERVER_RELOAD=false
SERVER_PORT=8000
LOG_LEVEL=WARNING
DATABASE_URL=postgresql+asyncpg://admin:secure-password@prod-db.company.com:5432/resume
REDIS_URL=redis://prod-redis.company.com:6379/0
CORS_ORIGINS=["https://yourdomain.com", "https://api.yourdomain.com"]
CELERY_TASK_TIME_LIMIT=3600
MAX_UPLOAD_SIZE_MB=50
GEMINI_TIMEOUT_SECONDS=60
```

### Scenario 4: Testing/CI Environment
```bash
ENVIRONMENT=test
SERVER_RELOAD=false
DATABASE_URL=sqlite+aiosqlite:///./test.db
REDIS_URL=redis://localhost:6379/1
CORS_ORIGINS=["*"]
LOG_LEVEL=DEBUG
CELERY_TASK_TIME_LIMIT=300
```

---

## Command Examples

### Docker Compose with Custom Port
```bash
# Override port without changing .env
docker compose up -d -e SERVER_PORT=8080
```

### Run with Custom Configuration File
```bash
# Load from custom .env file
export $(cat .env.custom | xargs) && python app/main.py
```

### Export Environment Variables
```bash
# Linux/Mac
set -a && source .env && set +a

# PowerShell
Get-Content .env | ForEach-Object {
    $name, $value = $_.split("=")
    if ($name) { [Environment]::SetEnvironmentVariable($name, $value) }
}
```

### Verify Configuration
```bash
# List all environment variables
env | grep -E '^(APP_|SERVER_|DATABASE_|GEMINI_|CELERY_|CORS_|WEIGHT_|TFIDF_)'

# Check specific variable
echo $SERVER_PORT
```

---

## Troubleshooting Configuration Issues

### Issue: "JSONDecodeError" for list fields
**Cause:** List values not in JSON format
**Fix:** Use JSON syntax in `.env`:
```bash
# ❌ Wrong
CORS_ORIGINS=*
# ✅ Correct
CORS_ORIGINS=["*"]
```

### Issue: "Database connection error"
**Cause:** Invalid DATABASE_URL
**Fix:** Check connection string format:
```bash
# PostgreSQL
postgresql+asyncpg://user:password@host:port/dbname

# SQLite
sqlite+aiosqlite:///./path/to/file.db
```

### Issue: Gemini API 404 errors
**Cause:** Wrong model name or base URL
**Fix:** Verify settings:
```bash
# ✅ Correct
GEMINI_MODEL=models/gemini-2.5-flash
GEMINI_API_BASE_URL=https://generativelanguage.googleapis.com/v1beta

# ❌ Wrong
GEMINI_MODEL=gemini-2.5-flash
```

### Issue: CORS errors in browser
**Cause:** CORS_ORIGINS not matching request origin
**Fix:** Update CORS_ORIGINS:
```bash
# Allow all (development only)
CORS_ORIGINS=["*"]

# Specific domains (production)
CORS_ORIGINS=["https://domain1.com", "https://domain2.com"]
```

### Issue: Weights don't sum to 1.0
**Cause:** Matching weight configuration
**Note:** Weights don't have to sum to 1.0, they're used as multipliers
```bash
# These are fine
WEIGHT_SKILL=0.4
WEIGHT_EXPERIENCE=0.3
WEIGHT_EDUCATION=0.1
WEIGHT_KEYWORD=0.2
# Total = 1.0 (recommended but not required)
```

---

## Configuration Priority

Environment variables are loaded in this order (first found wins):
1. **OS Environment Variables** - Already set in shell/system
2. **.env file** - Local development overrides
3. **Default values** - Hardcoded in `app/core/config.py`

To override a setting:
```bash
# Method 1: .env file (recommended for development)
echo "SERVER_PORT=9000" >> .env

# Method 2: Export environment variable (good for one-off runs)
export SERVER_PORT=9000
python app/main.py

# Method 3: Docker/shell prefix (good for CI/CD)
SERVER_PORT=9000 docker compose up
```

---

## Validation Tips

### Check if configuration loaded correctly
```python
# In Python code:
from app.core.config import get_settings
settings = get_settings()
print(f"Server port: {settings.server_port}")
print(f"Database URL: {settings.database_url}")
```

### View effective configuration
```bash
# Create a test script to print all settings
python -c "from app.core.config import get_settings; import json; s = get_settings(); print(json.dumps(s.model_dump(), indent=2, default=str))"
```

### Test specific configuration
```bash
# Test with different database
TEST_DB=sqlite:///./test.db python -m pytest

# Test with custom Gemini endpoint
GEMINI_API_BASE_URL=http://localhost:8001/v1beta python app/main.py
```

---

## Best Practices

### ✅ Do:
- ✅ Use `.env` file for local development
- ✅ Use JSON format for lists
- ✅ Set ENVIRONMENT variable appropriately
- ✅ Use strong passwords for production
- ✅ Document custom configurations
- ✅ Keep sensitive values out of git
- ✅ Use `.gitignore` for `.env` files

### ❌ Don't:
- ❌ Commit `.env` with secrets to git
- ❌ Use JSON quotes in shell export (unnecessary)
- ❌ Mix string and boolean values
- ❌ Change DATABASE_URL without migration
- ❌ Use `*` for CORS_ORIGINS in production
- ❌ Set task timeouts too low
- ❌ Store credentials in code comments

---

## Performance Tuning

### For High Load
```bash
CELERY_TASK_TIME_LIMIT=7200
CELERY_TASK_SOFT_TIME_LIMIT=6900
GEMINI_TIMEOUT_SECONDS=120
GEMINI_MAX_RETRIES=5
TFIDF_MAX_FEATURES=10000
MAX_UPLOAD_SIZE_MB=50
```

### For Low Resource Servers
```bash
CELERY_TASK_TIME_LIMIT=900
CELERY_TASK_SOFT_TIME_LIMIT=800
GEMINI_TIMEOUT_SECONDS=15
TFIDF_MAX_FEATURES=2000
MAX_UPLOAD_SIZE_MB=5
```

### For Development/Testing
```bash
SERVER_RELOAD=true
LOG_LEVEL=DEBUG
GEMINI_TIMEOUT_SECONDS=60
CELERY_TASK_TIME_LIMIT=3600
```

---

## References

- Full documentation: [CONFIGURATION.md](CONFIGURATION.md)
- Implementation details: [DYNAMIC_CONFIGURATION_CHANGES.md](DYNAMIC_CONFIGURATION_CHANGES.md)
- Completion checklist: [CONFIGURATION_COMPLETION_CHECKLIST.md](CONFIGURATION_COMPLETION_CHECKLIST.md)
- Config class: [app/core/config.py](app/core/config.py)
- Environment template: [.env](.env)

---

## Need Help?

1. **Check the documentation**: [CONFIGURATION.md](CONFIGURATION.md)
2. **Review examples**: See the scenario examples above
3. **Check logs**: `LOG_LEVEL=DEBUG` for verbose output
4. **Test configuration**: Use Python to verify settings load
5. **Review defaults**: Check `app/core/config.py` for default values

---

**Last Updated:** 2024
**Configuration Status:** ✅ Production Ready
**All values dynamically configurable via environment variables**
