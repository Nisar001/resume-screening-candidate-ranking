# Error Handling & Troubleshooting Guide

## Overview

This guide helps you understand, diagnose, and resolve common issues with the Resume Screening Platform API.

---

## Error Response Formats

### Standard Error Response
```json
{
  "detail": "Error message describing what went wrong"
}
```

### HTTP Status Codes Used
- **200 OK** - Request successful
- **400 Bad Request** - Invalid input, validation error
- **404 Not Found** - Resource doesn't exist
- **500 Internal Server Error** - Server-side error
- **503 Service Unavailable** - Service temporarily down

---

## Common Issues & Solutions

### 1. GEMINI_API_KEY Not Configured

**Error Message:**
```
GenAI service unavailable. Please ensure GEMINI_API_KEY is configured.
```

**Symptoms:**
- `/genai/resume-feedback` returns feedback about GenAI being unavailable
- `/genai/jd-alignment` returns the same message
- No AI-powered insights generated

**Root Cause:**
- `GEMINI_API_KEY` environment variable not set
- Invalid or expired API key
- API key has insufficient permissions

**Solutions:**

1. **Get API Key:**
   ```
   Visit: https://aistudio.google.com/app/apikey
   Sign in with Google account
   Click "Create API key"
   Copy the key
   ```

2. **Set in .env file:**
   ```bash
   # Edit .env file
   GEMINI_API_KEY=your-api-key-here
   ```

3. **Restart API Container:**
   ```bash
   docker-compose restart api
   ```

4. **Verify Configuration:**
   ```bash
   docker-compose logs api | grep -i gemini
   # Should see: "Gemini API configured" or similar
   ```

5. **Test GenAI Endpoint:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/genai/resume-feedback \
     -H "X-User-Id: test-user" \
     -H "Content-Type: application/json" \
     -d '{"candidate_id": "<id>", "job_id": "<id>"}'
   ```

**If Still Not Working:**
- Check API key is valid: https://aistudio.google.com/app/apikey
- Verify no typos in .env file
- Ensure file is: `.env` (not `.env.example`)
- Check file permissions: `ls -la .env`

---

### 2. File Upload Fails with "Unsupported File Type"

**Error Message:**
```json
{
  "detail": "Unsupported file type. Allowed: pdf, docx, txt"
}
```

**Symptoms:**
- POST /resumes/upload returns 415 error
- POST /job/upload returns 415 error
- Error occurs even with correct file extension

**Root Causes:**
1. File extension not in allowed list (.pdf, .docx, .txt)
2. File content doesn't match extension (e.g., renamed .exe as .txt)
3. Corrupted file
4. Binary file disguised as text

**Solutions:**

1. **Check File Extension:**
   ```bash
   # Supported formats
   ✓ .pdf      - PDF documents
   ✓ .docx     - Microsoft Word (2007+)
   ✓ .txt      - Plain text files
   
   # Not supported
   ✗ .doc      - Use .docx instead
   ✗ .odt      - Use PDF or convert to DOCX
   ✗ .jpg/.png - Use text format
   ```

2. **Convert File Format:**
   ```bash
   # Convert DOCX to PDF (using LibreOffice/Word)
   libreoffice --headless --convert-to pdf resume.docx
   
   # Convert PDF to text (using pdftotext)
   pdftotext resume.pdf resume.txt
   
   # From Word to DOCX
   # Just save in Word as .docx format
   ```

3. **Verify File Content:**
   ```bash
   # Check file is readable
   file resume.pdf
   # Output should be: PDF document
   
   file resume.txt
   # Output should be: ASCII text or UTF-8 Unicode text
   ```

4. **Create Valid Test File:**
   ```bash
   # Create simple text file
   echo "John Doe
   Software Engineer
   Python, FastAPI, PostgreSQL" > resume.txt
   
   # Verify file
   cat resume.txt
   
   # Upload
   curl -X POST http://localhost:8000/api/v1/resumes/upload \
     -H "X-User-Id: test-user" \
     -F "file=@resume.txt"
   ```

---

### 3. Match Not Found - 404 Error

**Error Message:**
```json
{
  "detail": "Match result not found for candidate xyz... and job abc.... Run /match/run endpoint first to generate match results."
}
```

**Symptoms:**
- GET /match/candidate/{id} returns 404
- No matching results available
- Error occurs after successful uploads

**Root Cause:**
The matching algorithm hasn't been run for this candidate-job pair yet.

**Solutions:**

1. **Run Matching Algorithm First:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/match/run \
     -H "X-User-Id: test-user" \
     -H "Content-Type: application/json" \
     -d '{
       "job_id": "987f6543-a21b-45c6-b789-123456789012",
       "candidate_ids": ["123e4567-e89b-12d3-a456-426614174000"]
     }'
   ```

2. **Correct API Call Sequence:**
   ```bash
   # 1. Upload resume
   RESUME_ID=$(curl ... POST /resumes/upload)
   
   # 2. Upload job
   JOB_ID=$(curl ... POST /job/upload)
   
   # 3. Run matching
   curl -X POST /match/run \
     -d "{\"job_id\": \"$JOB_ID\", \"candidate_ids\": [\"$RESUME_ID\"]}"
   
   # 4. Query results
   curl GET /match/candidate/$RESUME_ID?job_id=$JOB_ID
   ```

3. **Verify IDs Are Correct:**
   ```bash
   # IDs should be UUID format (36 characters)
   # Example: 123e4567-e89b-12d3-a456-426614174000
   
   echo "Resume ID length: ${#RESUME_ID}"  # Should be 36
   echo "Job ID length: ${#JOB_ID}"        # Should be 36
   ```

---

### 4. Validation Error - Missing Required Fields

**Error Message:**
```json
{
  "detail": "Validation Error: job_id is required"
}
```

**Symptoms:**
- POST /match/run returns 400
- Field validation fails
- Required parameters missing

**Solutions:**

1. **For POST /match/run:**
   ```bash
   # ✗ Wrong - missing fields
   curl -X POST /match/run \
     -d '{}' # Empty body
   
   # ✓ Correct - all fields present
   curl -X POST /match/run \
     -d '{
       "job_id": "987f...",
       "candidate_ids": ["123e...", "456a..."]
     }'
   ```

2. **For GET Queries:**
   ```bash
   # ✗ Wrong - missing job_id query param
   curl "http://localhost:8000/api/v1/match/candidates"
   
   # ✓ Correct - includes job_id
   curl "http://localhost:8000/api/v1/match/candidates?job_id=987f..."
   ```

3. **Check Request Headers:**
   ```bash
   # ✗ Wrong - missing X-User-Id
   curl -X POST /match/run -d '{...}'
   
   # ✓ Correct - includes required header
   curl -X POST /match/run \
     -H "X-User-Id: test-user" \
     -H "Content-Type: application/json" \
     -d '{...}'
   ```

---

### 5. 500 Internal Server Error

**Error Message:**
```
500 Internal Server Error
```

**Symptoms:**
- Endpoint returns 500 status
- No error details in response
- Works sometimes but fails randomly
- Error appears in container logs

**Solutions:**

1. **Check Docker Logs:**
   ```bash
   docker-compose logs api | tail -50
   # Look for Python stack traces
   ```

2. **Common Causes:**
   
   **Database Connection Error:**
   ```bash
   # Check database container
   docker-compose ps | grep db
   
   # Check database logs
   docker-compose logs db
   
   # Restart database
   docker-compose restart db
   ```

   **Memory Issue:**
   ```bash
   # Check container resource usage
   docker stats
   
   # Increase Docker memory limit in Docker Desktop settings
   ```

   **File System Issue:**
   ```bash
   # Check available disk space
   df -h
   
   # Clear Docker cache if needed
   docker system prune
   ```

3. **Detailed Debugging:**
   ```bash
   # View full error logs
   docker-compose logs -f api
   
   # Look for specific error patterns
   docker-compose logs api | grep -i error
   docker-compose logs api | grep -i traceback
   ```

4. **Restart Services:**
   ```bash
   # Restart API
   docker-compose restart api
   
   # Or full restart
   docker-compose down
   docker-compose up -d
   ```

---

### 6. Database Connection Refused

**Error Message:**
```
Error: could not connect to server: Connection refused
```

**Symptoms:**
- API fails to start
- Logs show database connection errors
- Container exits immediately

**Solutions:**

1. **Check Database Status:**
   ```bash
   docker-compose ps | grep db
   # STATUS should show "Healthy" or "Up X seconds"
   ```

2. **Restart Database:**
   ```bash
   docker-compose restart db
   sleep 10  # Wait for database to start
   docker-compose logs db | grep "ready to accept"
   ```

3. **Check Database Port:**
   ```bash
   # Verify port 5432 is accessible
   curl -v telnet://localhost:5432
   
   # Or using nc
   nc -zv localhost 5432
   ```

4. **Verify Connection String:**
   ```bash
   # In .env file
   DATABASE_URL=postgresql+asyncpg://admin:password@db:5432/resume_platform
   
   # Components:
   # - User: admin
   # - Password: password (check in docker-compose.yml)
   # - Host: db (Docker service name, not localhost)
   # - Port: 5432
   # - Database: resume_platform
   ```

5. **Full Reset:**
   ```bash
   # Stop containers
   docker-compose down -v  # Remove volumes too
   
   # Clean images
   docker-compose build --no-cache
   
   # Restart
   docker-compose up -d
   
   # Wait for startup
   sleep 30
   
   # Verify
   docker-compose ps
   ```

---

### 7. File Extraction Fails

**Error Message:**
```json
{
  "detail": "File extraction error: Could not extract text from file"
}
```

**Symptoms:**
- File upload succeeds but extraction fails
- Candidate/Job shows empty text
- Processing status stays "pending"

**Solutions:**

1. **For PDF Files:**
   ```bash
   # Check if PDF is valid
   file resume.pdf
   # Should show: PDF document, version 1.4
   
   # Test with pdftotext
   pdftotext resume.pdf - | head -20
   
   # If PDF is scanned image, convert first
   # Use: pdfimages -> OCR -> Text
   ```

2. **For DOCX Files:**
   ```bash
   # Check if valid Office format
   file resume.docx
   # Should show: Microsoft Word 2007+
   
   # Verify it's not corrupted
   unzip -t resume.docx  # Should list contents without errors
   ```

3. **For TXT Files:**
   ```bash
   # Check encoding
   file -i resume.txt
   # Should show: text/plain; charset=utf-8 or ascii
   
   # If encoding is wrong, convert
   iconv -f ISO-8859-1 -t UTF-8 resume.txt > resume_fixed.txt
   ```

4. **Use Simpler Format:**
   - If PDF extraction fails, try TXT format instead
   - Convert complex DOCX to simple PDF or TXT
   - Keep file content to text only (avoid images, tables, special formatting)

---

### 8. Matching Algorithm Returns Empty Results

**Error Message:**
```json
{
  "results": []
}
```

**Symptoms:**
- /match/run completes but returns no results
- /match/candidates returns empty list
- No error thrown, just empty results

**Solutions:**

1. **Verify Input Data:**
   ```bash
   # Ensure resume has content
   curl http://localhost:8000/api/v1/resumes/<id> \
     -H "X-User-Id: test-user" | jq '.extracted_text' | head -20
   
   # Ensure job has content
   curl http://localhost:8000/api/v1/job/<id> \
     -H "X-User-Id: test-user" | jq '.raw_text' | head -20
   ```

2. **Check Data Quality:**
   - Resume should have at least 100 characters
   - Job description should have at least 100 characters
   - Both should contain meaningful text (not just whitespace)

3. **Verify Candidate IDs:**
   ```bash
   # Ensure candidate_ids are valid
   curl -X POST /match/run \
     -H "X-User-Id: test-user" \
     -H "Content-Type: application/json" \
     -d '{
       "job_id": "valid-id",
       "candidate_ids": ["valid-id-1", "valid-id-2"]  # Check these exist
     }'
   ```

4. **Check Database:**
   ```bash
   # Verify data was saved
   docker-compose exec db psql -U admin -d resume_platform -c \
     "SELECT COUNT(*) FROM candidate_profiles;"
   
   docker-compose exec db psql -U admin -d resume_platform -c \
     "SELECT COUNT(*) FROM job_descriptions;"
   ```

---

### 9. Container Won't Start

**Error:**
```
docker-compose up
Error response from daemon: OCI runtime error
```

**Symptoms:**
- Container exits immediately
- Logs show "1" or "127" as exit code
- API won't respond

**Solutions:**

1. **Check Logs:**
   ```bash
   docker-compose logs api
   # Look for specific error messages
   ```

2. **Check Image:**
   ```bash
   # Rebuild without cache
   docker-compose build --no-cache api
   
   # Check image exists
   docker images | grep api
   ```

3. **Check Volumes:**
   ```bash
   # Verify no permission issues
   ls -la ./data  # Should be readable
   
   # Check disk space
   df -h .
   ```

4. **Full Reset:**
   ```bash
   # Remove everything and start fresh
   docker-compose down -v
   docker system prune -af
   docker-compose build --no-cache
   docker-compose up -d
   ```

---

## Debugging Techniques

### Enable Debug Logging

1. **Update .env:**
   ```
   LOG_LEVEL=DEBUG
   ```

2. **Restart API:**
   ```bash
   docker-compose restart api
   ```

3. **View Detailed Logs:**
   ```bash
   docker-compose logs -f api
   # Will show DEBUG level messages
   ```

### Check Configuration

```bash
# Verify all settings loaded correctly
docker-compose exec api python -c "
from app.core.config import get_settings
s = get_settings()
print(f'Database: {s.database_url}')
print(f'Redis: {s.redis_url}')
print(f'Gemini Key Set: {bool(s.gemini_api_key)}')
print(f'Log Level: {s.log_level}')
"
```

### Test Individual Components

```bash
# Test database connection
docker-compose exec api python -c "
import asyncio
from app.db.connection import get_db_connection
print(asyncio.run(get_db_connection()))
"

# Test Redis connection
docker-compose exec api python -c "
import redis
r = redis.Redis(host='redis', port=6379)
print(r.ping())
"
```

### View Database State

```bash
# Connect to database
docker-compose exec db psql -U admin -d resume_platform

# List tables
\dt

# Check record count
SELECT COUNT(*) FROM candidate_profiles;
SELECT COUNT(*) FROM job_descriptions;
SELECT COUNT(*) FROM match_results;

# Exit
\q
```

---

## Performance Issues

### API Response Slow

**Check:**
1. Database query performance
2. File extraction time
3. Matching algorithm complexity

**Solutions:**
```bash
# View response times in logs
docker-compose logs api | grep "Completed"

# Optimize database queries
# Monitor with:
docker-compose exec db PGPASSWORD=password psql -U admin -d resume_platform -c \
  "SELECT query, mean_exec_time FROM pg_stat_statements ORDER BY mean_exec_time DESC;"
```

### High Memory Usage

```bash
# Check memory
docker stats api

# If high:
# 1. Reduce batch size (upload fewer files at once)
# 2. Restart container
# 3. Increase Docker memory limit
```

### High CPU Usage

```bash
# Check CPU
docker stats api

# If high:
# 1. Reduce concurrent operations
# 2. Check for infinite loops in logs
# 3. Profile with: python -m cProfile -s cumtime
```

---

## Support Resources

### Useful Commands

```bash
# Complete container health check
docker-compose ps
docker-compose logs
docker-compose stats

# Full diagnostic
docker-compose logs -f api &
docker-compose logs -f db &
docker-compose logs -f redis &

# Force rebuild
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d

# View configuration
cat .env
cat docker-compose.yml
```

### Additional Logs Locations

- **API Logs**: `docker-compose logs api`
- **Database Logs**: `docker-compose logs db`
- **Redis Logs**: `docker-compose logs redis`
- **Celery Logs**: `docker-compose logs worker`
- **Nginx Logs**: Inside container at `/var/log/nginx/`

### Emergency Restart

```bash
# If everything is broken:
docker-compose down -v      # Stop and remove volumes
docker system prune -af     # Clean up everything
docker-compose build        # Rebuild images
docker-compose up -d        # Start fresh
sleep 30                    # Wait for startup
docker-compose logs -f api  # Monitor startup
```

---

**Last Updated:** January 24, 2026  
**Version:** 1.0  
**Platform:** AI Resume Screening Platform
