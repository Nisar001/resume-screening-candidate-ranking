# API Testing Guide - Resume Screening Platform

## Overview
This guide provides detailed instructions on how to test all endpoints of the Resume Screening Platform API. The platform performs intelligent resume-to-job matching, ranking, and AI-powered feedback generation.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [API Overview](#api-overview)
3. [Getting Started](#getting-started)
4. [Endpoint Testing](#endpoint-testing)
5. [Complete Workflow Examples](#complete-workflow-examples)
6. [Troubleshooting](#troubleshooting)
7. [Performance Tips](#performance-tips)

---

## Prerequisites

### Required Tools
- **Postman** (recommended) or **curl** / **Thunder Client**
- **VS Code REST Client** extension (alternative)
- Docker containers running (verify with `docker-compose ps`)

### Check API Status
```bash
# Verify API is running
curl http://localhost:8000/api/v1/system/health

# Expected response:
# {"status":"ok","service":"AI Resume Screening Platform"}
```

### Setup Postman Collection
1. Import `Resume_Screening_API.postman_collection.json`
2. Import `Resume_Screening_API.postman_environment.json`
3. In Postman, set environment variables:
   - `base_url`: http://localhost:8000
   - `X-User-Id`: your-unique-user-id (will auto-generate)

---

## API Overview

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication
All endpoints (except health) require:
```
Header: X-User-Id: <your-user-id>
```

### Core Endpoints
```
GET    /system/health                          → Health check
POST   /resumes/upload                         → Upload resume
POST   /job/upload                             → Upload job description
POST   /match/run                              → Run matching algorithm
GET    /match/candidates?job_id=<job_id>      → List matched candidates
GET    /match/candidate/<id>?job_id=<job_id>  → Get candidate details
POST   /genai/resume-feedback                  → Get AI feedback on resume
POST   /genai/jd-alignment                     → Get JD alignment analysis
GET    /notifications                          → List notifications
POST   /notifications/<id>/read                → Mark notification as read
POST   /notifications/preferences              → Update notification preferences
WS     /ws                                     → WebSocket for real-time updates
```

---

## Getting Started

### Step 1: Generate Test Data

Run the test data generator to create sample resumes and jobs:

```bash
# From project root directory
python scripts/generate_test_data.py

# Output will show generated IDs:
# Created resume: 123e4567-e89b-12d3-a456-426614174000
# Created job: 987f6543-a21b-45c6-b789-123456789012
```

**OR manually upload files:**

### Step 2: Upload a Resume

**Endpoint:** `POST /resumes/upload`

**Request Headers:**
```
X-User-Id: test-user-001
Content-Type: multipart/form-data
```

**Request Body:**
```
file: <your-resume.pdf or .docx or .txt>
```

**Example with curl:**
```bash
curl -X POST http://localhost:8000/api/v1/resumes/upload \
  -H "X-User-Id: test-user-001" \
  -F "file=@resume_john_doe.pdf"
```

**Success Response (200):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "test-user-001",
  "filename": "resume_john_doe.pdf",
  "file_size": 245678,
  "mime_type": "application/pdf",
  "extracted_text": "John Doe\nSoftware Engineer...",
  "extraction_status": "completed",
  "created_at": "2026-01-24T10:00:00Z"
}
```

**Error Responses:**
```json
// 400 - No file provided
{"detail": "No file provided"}

// 415 - Unsupported file type
{"detail": "Unsupported file type. Allowed: pdf, docx, txt"}
```

### Step 3: Upload a Job Description

**Endpoint:** `POST /job/upload`

**Request Headers:**
```
X-User-Id: test-user-001
Content-Type: multipart/form-data
```

**Request Body:**
```
file: <job_description.pdf or .txt>
```

**Example with curl:**
```bash
curl -X POST http://localhost:8000/api/v1/job/upload \
  -H "X-User-Id: test-user-001" \
  -F "file=@senior_dev_job.txt"
```

**Success Response (200):**
```json
{
  "id": "987f6543-a21b-45c6-b789-123456789012",
  "user_id": "test-user-001",
  "filename": "senior_dev_job.txt",
  "file_size": 1234,
  "mime_type": "text/plain",
  "raw_text": "Senior Software Developer...",
  "title": "Senior Software Developer",
  "created_at": "2026-01-24T10:01:00Z"
}
```

---

## Endpoint Testing

### 1. Health Check

**Endpoint:** `GET /system/health`

**No authentication required**

```bash
curl http://localhost:8000/api/v1/system/health
```

**Response:**
```json
{"status":"ok","service":"AI Resume Screening Platform"}
```

---

### 2. Run Matching Algorithm

**Endpoint:** `POST /match/run`

**Headers:**
```
X-User-Id: test-user-001
Content-Type: application/json
```

**Request Body:**
```json
{
  "job_id": "987f6543-a21b-45c6-b789-123456789012",
  "candidate_ids": [
    "123e4567-e89b-12d3-a456-426614174000",
    "456a7890-b12c-34d5-e678-901234567890"
  ]
}
```

**curl Example:**
```bash
curl -X POST http://localhost:8000/api/v1/match/run \
  -H "X-User-Id: test-user-001" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "987f6543-a21b-45c6-b789-123456789012",
    "candidate_ids": ["123e4567-e89b-12d3-a456-426614174000"]
  }'
```

**Success Response (200):**
```json
{
  "results": [
    {
      "candidate_id": "123e4567-e89b-12d3-a456-426614174000",
      "job_id": "987f6543-a21b-45c6-b789-123456789012",
      "aggregate_score": 0.82,
      "feature_scores": {
        "skill": 0.90,
        "experience": 0.75,
        "education": 0.80,
        "keyword": 0.78,
        "rank": 1
      },
      "strengths": [
        "Strong Python expertise",
        "5+ years of experience",
        "Relevant certifications"
      ],
      "weaknesses": [
        "Limited DevOps experience",
        "No AWS certification"
      ],
      "skill_gaps": [
        "Kubernetes",
        "GraphQL"
      ],
      "explanation": "Strong candidate with solid fundamentals..."
    }
  ]
}
```

**Error Responses:**
```json
// 400 - Missing job_id
{"detail": "Validation Error: job_id is required"}

// 400 - Empty candidate list
{"detail": "Validation Error: At least one candidate_id is required"}

// 400 - Invalid candidate/job
{"detail": "Matching Error: Candidate not found"}
```

---

### 3. List Ranked Candidates

**Endpoint:** `GET /match/candidates`

**Query Parameters:**
```
job_id: <job_id> (required)
```

**Example:**
```bash
curl "http://localhost:8000/api/v1/match/candidates?job_id=987f6543-a21b-45c6-b789-123456789012" \
  -H "X-User-Id: test-user-001"
```

**Response:**
```json
{
  "results": [
    {
      "candidate_id": "123e4567-e89b-12d3-a456-426614174000",
      "aggregate_score": 0.82,
      "feature_scores": {
        "skill": 0.90,
        "experience": 0.75,
        "education": 0.80,
        "keyword": 0.78,
        "rank": 1
      },
      "strengths": [...],
      "weaknesses": [...],
      "skill_gaps": [...]
    }
  ]
}
```

---

### 4. Get Candidate Details

**Endpoint:** `GET /match/candidate/{candidate_id}`

**Query Parameters:**
```
job_id: <job_id> (required)
```

**Example:**
```bash
curl "http://localhost:8000/api/v1/match/candidate/123e4567-e89b-12d3-a456-426614174000?job_id=987f6543-a21b-45c6-b789-123456789012" \
  -H "X-User-Id: test-user-001"
```

**Response:**
```json
{
  "candidate_id": "123e4567-e89b-12d3-a456-426614174000",
  "job_id": "987f6543-a21b-45c6-b789-123456789012",
  "aggregate_score": 0.82,
  "feature_scores": {
    "skill": 0.90,
    "experience": 0.75,
    "education": 0.80,
    "keyword": 0.78,
    "rank": 1
  },
  "strengths": [...],
  "weaknesses": [...],
  "skill_gaps": [...],
  "explanation": "Detailed explanation of the match..."
}
```

**Error Response (404):**
```json
{
  "detail": "Match result not found for candidate 123e4567... and job 987f6543.... Run /match/run endpoint first to generate match results."
}
```

---

### 5. Get AI Resume Feedback

**Endpoint:** `POST /genai/resume-feedback`

**Note:** Requires GEMINI_API_KEY to be set. Without it, returns a helpful message.

**Headers:**
```
X-User-Id: test-user-001
Content-Type: application/json
```

**Request Body:**
```json
{
  "candidate_id": "123e4567-e89b-12d3-a456-426614174000",
  "job_id": "987f6543-a21b-45c6-b789-123456789012"
}
```

**curl Example:**
```bash
curl -X POST http://localhost:8000/api/v1/genai/resume-feedback \
  -H "X-User-Id: test-user-001" \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": "123e4567-e89b-12d3-a456-426614174000",
    "job_id": "987f6543-a21b-45c6-b789-123456789012"
  }'
```

**Success Response (200) - With GEMINI_API_KEY:**
```json
{
  "feedback": "John's resume is well-structured and demonstrates strong technical skills. However, you could improve the impact by:\n1. Adding quantifiable achievements\n2. Including specific metrics for project outcomes\n3. Highlighting leadership experience..."
}
```

**Success Response (200) - Without GEMINI_API_KEY:**
```json
{
  "feedback": "GenAI service unavailable. Please ensure GEMINI_API_KEY is configured."
}
```

**To Enable GenAI Features:**
1. Get GEMINI_API_KEY from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Update `.env` file:
   ```
   GEMINI_API_KEY=your-api-key-here
   ```
3. Restart containers:
   ```bash
   docker-compose restart api
   ```

---

### 6. Get JD Alignment Analysis

**Endpoint:** `POST /genai/jd-alignment`

**Headers:**
```
X-User-Id: test-user-001
Content-Type: application/json
```

**Request Body:**
```json
{
  "candidate_id": "123e4567-e89b-12d3-a456-426614174000",
  "job_id": "987f6543-a21b-45c6-b789-123456789012"
}
```

**Response:**
```json
{
  "feedback": "This candidate has strong alignment with the job requirements. Key alignments:\n\nMatched Requirements:\n- Python (Expert vs Required)\n- FastAPI (Advanced vs Required)\n- Docker (Intermediate vs Required)\n- PostgreSQL (Intermediate vs Required)\n\nGaps:\n- Kubernetes (Not listed vs Required)\n- AWS Services (Not mentioned vs Required)\n\nOverall Match: 82% alignment"
}
```

---

### 7. Get Notifications

**Endpoint:** `GET /notifications`

**Example:**
```bash
curl "http://localhost:8000/api/v1/notifications" \
  -H "X-User-Id: test-user-001"
```

**Response:**
```json
{
  "total": 2,
  "notifications": [
    {
      "id": "notif-001",
      "user_id": "test-user-001",
      "type": "match_completed",
      "title": "Matching Complete",
      "message": "Resume matching completed for job ID xyz123",
      "read": false,
      "metadata": {
        "job_id": "987f6543-a21b-45c6-b789-123456789012",
        "candidate_count": 5
      },
      "created_at": "2026-01-24T10:15:00Z"
    }
  ]
}
```

---

### 8. Mark Notification as Read

**Endpoint:** `POST /notifications/{notification_id}/read`

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/notifications/notif-001/read" \
  -H "X-User-Id: test-user-001"
```

**Response:**
```json
{
  "success": true,
  "message": "Notification marked as read"
}
```

---

## Complete Workflow Examples

### Workflow 1: Basic Matching

```bash
# 1. Upload a resume
RESUME_ID=$(curl -s -X POST http://localhost:8000/api/v1/resumes/upload \
  -H "X-User-Id: user-001" \
  -F "file=@resume.pdf" | jq -r '.id')

# 2. Upload a job
JOB_ID=$(curl -s -X POST http://localhost:8000/api/v1/job/upload \
  -H "X-User-Id: user-001" \
  -F "file=@job.txt" | jq -r '.id')

# 3. Run matching
curl -X POST http://localhost:8000/api/v1/match/run \
  -H "X-User-Id: user-001" \
  -H "Content-Type: application/json" \
  -d "{\"job_id\": \"$JOB_ID\", \"candidate_ids\": [\"$RESUME_ID\"]}"

# 4. Get results
curl "http://localhost:8000/api/v1/match/candidates?job_id=$JOB_ID" \
  -H "X-User-Id: user-001"
```

### Workflow 2: Get AI Feedback

```bash
# After running matching (from Workflow 1)

# Get resume feedback
curl -X POST http://localhost:8000/api/v1/genai/resume-feedback \
  -H "X-User-Id: user-001" \
  -H "Content-Type: application/json" \
  -d "{\"candidate_id\": \"$RESUME_ID\", \"job_id\": \"$JOB_ID\"}"

# Get JD alignment
curl -X POST http://localhost:8000/api/v1/genai/jd-alignment \
  -H "X-User-Id: user-001" \
  -H "Content-Type: application/json" \
  -d "{\"candidate_id\": \"$RESUME_ID\", \"job_id\": \"$JOB_ID\"}"
```

### Workflow 3: Full Pipeline

```bash
#!/bin/bash
# complete_test.sh

USER_ID="test-user-$(date +%s)"

echo "Testing Resume Screening Platform"
echo "User: $USER_ID"
echo ""

# Health check
echo "1. Health Check..."
curl -s http://localhost:8000/api/v1/system/health | jq '.'

# Upload resume
echo -e "\n2. Uploading Resume..."
RESUME_ID=$(curl -s -X POST http://localhost:8000/api/v1/resumes/upload \
  -H "X-User-Id: $USER_ID" \
  -F "file=@test_resumes/resume_1.txt" | jq -r '.id')
echo "Resume ID: $RESUME_ID"

# Upload job
echo -e "\n3. Uploading Job..."
JOB_ID=$(curl -s -X POST http://localhost:8000/api/v1/job/upload \
  -H "X-User-Id: $USER_ID" \
  -F "file=@test_jobs/job_1.txt" | jq -r '.id')
echo "Job ID: $JOB_ID"

# Run matching
echo -e "\n4. Running Matching..."
curl -s -X POST http://localhost:8000/api/v1/match/run \
  -H "X-User-Id: $USER_ID" \
  -H "Content-Type: application/json" \
  -d "{\"job_id\": \"$JOB_ID\", \"candidate_ids\": [\"$RESUME_ID\"]}" | jq '.'

# Get results
echo -e "\n5. Listing Candidates..."
curl -s "http://localhost:8000/api/v1/match/candidates?job_id=$JOB_ID" \
  -H "X-User-Id: $USER_ID" | jq '.'

# Get candidate details
echo -e "\n6. Getting Candidate Details..."
curl -s "http://localhost:8000/api/v1/match/candidate/$RESUME_ID?job_id=$JOB_ID" \
  -H "X-User-Id: $USER_ID" | jq '.'

echo -e "\n✅ Testing Complete!"
```

---

## Troubleshooting

### Issue: 400 Bad Request on /match/run

**Symptoms:**
```
"detail": "Matching Error: Candidate not found"
```

**Solutions:**
1. Verify candidate exists: Check resume was uploaded successfully
2. Use correct ID: Ensure you're using the exact ID returned from upload
3. Same user: Ensure X-User-Id matches the one used in upload

### Issue: 404 on /match/candidate/{id}

**Symptoms:**
```
"detail": "Match result not found..."
```

**Solutions:**
1. Run /match/run first: Must generate match results before querying
2. Verify parameters: Ensure both candidate_id and job_id are correct
3. Check database: Verify match was saved (check logs)

### Issue: GenAI endpoints returning unavailable message

**Symptoms:**
```
"feedback": "GenAI service unavailable. Please ensure GEMINI_API_KEY is configured."
```

**Solutions:**
1. Get API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Add to `.env` file: `GEMINI_API_KEY=your-key`
3. Restart API: `docker-compose restart api`
4. Verify in logs: `docker-compose logs api | grep -i gemini`

### Issue: File upload fails with 415

**Symptoms:**
```
"detail": "Unsupported file type. Allowed: pdf, docx, txt"
```

**Solutions:**
1. Check file extension: Must be .pdf, .docx, or .txt
2. Check MIME type: File content must match extension
3. For PDFs: Ensure it's a valid PDF file
4. For DOCX: Ensure it's Office Open XML format

### Issue: Docker container not running

**Symptoms:**
```
curl: (7) Failed to connect to localhost port 8000
```

**Solutions:**
```bash
# Check container status
docker-compose ps

# Start containers
docker-compose up -d

# Check logs
docker-compose logs -f api
```

---

## Performance Tips

### 1. Batch Processing
Instead of uploading one resume at a time:
```bash
# Process multiple resumes
for file in resumes/*.pdf; do
  curl -X POST http://localhost:8000/api/v1/resumes/upload \
    -H "X-User-Id: $USER_ID" \
    -F "file=@$file" &
done
wait
```

### 2. Use Job IDs Efficiently
```bash
# Reuse job ID for multiple matching runs
JOB_ID="your-job-id"

# Match against multiple candidate sets
for candidate_file in candidate_sets/*.txt; do
  curl -X POST http://localhost:8000/api/v1/match/run \
    -H "X-User-Id: $USER_ID" \
    -H "Content-Type: application/json" \
    -d "{\"job_id\": \"$JOB_ID\", \"candidate_ids\": [...]}"
done
```

### 3. Optimize Large Batches
```bash
# For 1000+ candidates, use pagination
LIMIT=100
OFFSET=0

while [ $OFFSET -lt 1000 ]; do
  curl -s "http://localhost:8000/api/v1/match/candidates?job_id=$JOB_ID&limit=$LIMIT&offset=$OFFSET" \
    -H "X-User-Id: $USER_ID" | jq '.results[] | .candidate_id'
  OFFSET=$((OFFSET + LIMIT))
done
```

### 4. Caching Results
Store matching results locally to avoid re-running:
```bash
# Save results
curl -s "http://localhost:8000/api/v1/match/candidates?job_id=$JOB_ID" \
  -H "X-User-Id: $USER_ID" > job_matches_$JOB_ID.json

# Reuse results
cat job_matches_$JOB_ID.json | jq '.results'
```

---

## API Rate Limits

Current configuration (from `.env`):
- No strict rate limiting implemented
- Recommend: 100 requests/minute per user
- Batch operations: Process up to 1000 candidates per match/run

---

## Support

**For issues or questions:**
1. Check logs: `docker-compose logs api`
2. Verify configuration: `cat .env`
3. Test health: `curl http://localhost:8000/api/v1/system/health`
4. Review README: Check project documentation

---

**Last Updated:** January 24, 2026  
**API Version:** v1  
**Platform:** AI Resume Screening Candidate Ranking
