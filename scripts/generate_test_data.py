#!/usr/bin/env python3
"""
Test Data Generator for Resume Screening Platform

This script generates sample resume and job description files for testing the API.
Usage:
    python scripts/generate_test_data.py
    
Output:
    - Creates test_data/ directory
    - Generates 5 sample resumes
    - Generates 3 sample job descriptions
    - Displays file paths and IDs for API testing
"""

import os
import json
from pathlib import Path
from typing import List, Dict

# Test data directory
TEST_DATA_DIR = Path("test_data")
TEST_RESUMES_DIR = TEST_DATA_DIR / "resumes"
TEST_JOBS_DIR = TEST_DATA_DIR / "jobs"

# Sample resume content
SAMPLE_RESUMES = [
    {
        "filename": "resume_alice_python.txt",
        "content": """
ALICE JOHNSON
Email: alice@example.com | Phone: (555) 123-4567
LinkedIn: linkedin.com/in/alicejohnson

PROFESSIONAL SUMMARY
Experienced Python Developer with 5+ years of software development experience.
Specializing in backend development, API design, and database optimization.

EXPERIENCE
Senior Software Engineer | TechCorp Inc. | 2021-Present
- Led development of microservices architecture using FastAPI and PostgreSQL
- Reduced API response time by 40% through query optimization
- Managed team of 3 junior developers
- Technologies: Python, FastAPI, PostgreSQL, Redis, Docker

Python Developer | StartupXYZ | 2019-2021
- Developed RESTful APIs for e-commerce platform
- Implemented async task processing with Celery
- Technologies: Python, Django, MySQL, Celery, AWS

Junior Python Developer | WebSolutions Ltd. | 2018-2019
- Built automation scripts and tools
- Participated in code reviews and pair programming

EDUCATION
Bachelor of Science in Computer Science
University of Technology, 2018
GPA: 3.8/4.0

SKILLS
Languages: Python, JavaScript, SQL
Frameworks: FastAPI, Django, Flask
Databases: PostgreSQL, MySQL, MongoDB, Redis
Tools & Platforms: Docker, Kubernetes, AWS, Git
Soft Skills: Leadership, Problem-solving, Communication

CERTIFICATIONS
- AWS Solutions Architect Associate (2022)
- Python Professional Certification (2021)
"""
    },
    {
        "filename": "resume_bob_fullstack.txt",
        "content": """
BOB SMITH
Email: bob@example.com | Phone: (555) 234-5678
Portfolio: bobsmith.dev

PROFESSIONAL SUMMARY
Full-stack web developer with 4 years of experience building scalable web applications.
Proficient in React, Node.js, and cloud deployment.

EXPERIENCE
Full Stack Engineer | ModernWeb Corp | 2020-Present
- Developed responsive web applications using React and Node.js
- Implemented authentication and authorization systems
- Deployed applications on AWS using Terraform
- Improved frontend performance by 50% with code splitting
- Technologies: React, Node.js, Express, PostgreSQL, MongoDB

Frontend Developer | DigitalAgency | 2018-2020
- Built interactive UIs with React and Vue.js
- Implemented state management with Redux
- Collaborated with UX designers on UI/UX improvements
- Technologies: React, Vue.js, CSS3, Webpack

Web Developer Intern | StartupZZ | 2018
- Developed static websites with HTML, CSS, JavaScript

EDUCATION
Bootcamp Certificate - Full Stack Web Development
Coding Academy, 2018

SKILLS
Frontend: React, Vue.js, HTML5, CSS3, JavaScript (ES6+), TypeScript
Backend: Node.js, Express, Python (basic)
Databases: PostgreSQL, MongoDB
DevOps: AWS, Docker, Terraform, GitHub Actions
Tools: Git, REST APIs, GraphQL

PROJECTS
E-commerce Platform - React + Node.js + PostgreSQL
- Built full e-commerce solution with payment processing
- Implemented advanced filtering and search features

Real-time Chat Application - React + Socket.io
- Developed real-time messaging system
- Deployed on AWS EC2

CERTIFICATIONS
- AWS Developer Associate (2021)
- React Advanced Patterns (2022)
"""
    },
    {
        "filename": "resume_carol_junior.txt",
        "content": """
CAROL WILLIAMS
Email: carol@example.com | Phone: (555) 345-6789
GitHub: github.com/carolw

PROFESSIONAL SUMMARY
Recent graduate with strong foundational knowledge in web development.
Eager to learn and grow as a software engineer.

EXPERIENCE
Junior Developer | TechStartup Inc. | 2024-Present
- Assisted in API development using FastAPI
- Fixed bugs and implemented small features
- Learned Docker and containerization basics
- Technologies: Python, FastAPI, React, PostgreSQL

EDUCATION
Bachelor of Science in Information Technology
State University, May 2024
GPA: 3.6/4.0
Relevant Coursework: Data Structures, Web Development, Database Design

SKILLS
Languages: Python, JavaScript, Java
Frontend: React (basic), HTML5, CSS3
Backend: FastAPI (learning), Node.js (learning)
Databases: PostgreSQL, SQLite
Tools: Git, Docker (beginner), VSCode
Soft Skills: Teamwork, Willingness to learn, Problem-solving

PROJECTS
Academic E-commerce Project - Python + Flask + SQLite
- Built simple e-commerce website for university project
- Implemented CRUD operations and basic authentication

Personal Portfolio Website - React
- Created responsive portfolio website
- Deployed on GitHub Pages

CERTIFICATIONS
- Python Programming Basics (2023)
- Introduction to Web Development (2024)
- CompTIA A+ (2023)
"""
    },
    {
        "filename": "resume_david_devops.txt",
        "content": """
DAVID KUMAR
Email: david@example.com | Phone: (555) 456-7890
LinkedIn: linkedin.com/in/davidkumar

PROFESSIONAL SUMMARY
DevOps and Infrastructure Engineer with 6 years of experience.
Expert in cloud platforms, containerization, and CI/CD pipelines.

EXPERIENCE
Senior DevOps Engineer | CloudSystems Inc. | 2022-Present
- Designed and maintained Kubernetes clusters for 50+ services
- Implemented CI/CD pipelines using GitHub Actions and Jenkins
- Reduced deployment time by 60% with automated testing
- Technologies: Kubernetes, Docker, AWS, Terraform, GitHub Actions

DevOps Engineer | EnterpriseSoft Corp | 2019-2022
- Managed AWS infrastructure and auto-scaling groups
- Implemented monitoring with Prometheus and Grafana
- Developed Infrastructure as Code using Terraform
- Technologies: AWS, Docker, Terraform, Jenkins, ELK Stack

Systems Administrator | HostingCo | 2018-2019
- Managed Linux servers and network infrastructure
- Implemented backup and disaster recovery solutions

EDUCATION
Bachelor's Degree in Systems Administration
Technical Institute, 2018

SKILLS
Cloud Platforms: AWS, Google Cloud, Azure
Containerization: Docker, Kubernetes, Docker Compose
Infrastructure as Code: Terraform, CloudFormation
CI/CD: GitHub Actions, Jenkins, GitLab CI
Monitoring: Prometheus, Grafana, ELK Stack
Scripting: Python, Bash, Go
Databases: PostgreSQL, MySQL, DynamoDB
Tools: Git, Ansible, Helm, ArgoCD

CERTIFICATIONS
- AWS Solutions Architect Professional (2023)
- Certified Kubernetes Administrator (CKA) (2022)
- Docker Certified Associate (2021)
"""
    },
    {
        "filename": "resume_emma_datascience.txt",
        "content": """
EMMA BROWN
Email: emma@example.com | Phone: (555) 567-8901
GitHub: github.com/emmabrown

PROFESSIONAL SUMMARY
Data Scientist and ML Engineer with 3 years of experience in machine learning.
Specialized in NLP and recommendation systems.

EXPERIENCE
Machine Learning Engineer | AICompany Inc. | 2022-Present
- Developed NLP models for text classification using transformers
- Built recommendation engine reducing churn by 15%
- Deployed ML models using Docker and Kubernetes
- Technologies: Python, PyTorch, TensorFlow, Scikit-learn, AWS SageMaker

Data Scientist | FinTech Startup | 2021-2022
- Built predictive models for fraud detection
- Performed exploratory data analysis and feature engineering
- Created dashboards using Tableau and Power BI
- Technologies: Python, Pandas, SQL, Jupyter, Tableau

EDUCATION
Master's Degree in Data Science
University of Technology, 2021

Bachelor's Degree in Statistics
State University, 2019

SKILLS
Programming: Python, R, SQL
ML/AI: PyTorch, TensorFlow, Scikit-learn, XGBoost
NLP: NLTK, spaCy, Transformers, Hugging Face
Data: Pandas, NumPy, Matplotlib, Seaborn
Cloud: AWS (SageMaker, S3), Google Cloud
Databases: PostgreSQL, MongoDB, DynamoDB
Tools: Git, Jupyter, VSCode, Docker

PROJECTS
Resume Screening ML Model - Python + Scikit-learn
- Developed ML model to match resumes with job descriptions
- Achieved 92% accuracy on test set

Recommendation System - PyTorch
- Built collaborative filtering recommendation engine
- Deployed on AWS Lambda

CERTIFICATIONS
- AWS Machine Learning Specialty (2023)
- TensorFlow Developer Certificate (2022)
"""
    },
]

# Sample job descriptions
SAMPLE_JOBS = [
    {
        "filename": "job_senior_python_developer.txt",
        "content": """
JOB DESCRIPTION
Position: Senior Python Developer
Company: TechCorp Solutions
Location: Remote (US/Canada)
Salary: $120,000 - $160,000/year

ABOUT THE ROLE
We're seeking an experienced Python developer to lead our backend infrastructure team.
You'll architect scalable systems, mentor junior developers, and drive technical decisions.

RESPONSIBILITIES
- Design and implement microservices using FastAPI and async frameworks
- Optimize database queries and system performance
- Lead code reviews and establish best practices
- Mentor junior team members
- Collaborate with product and DevOps teams
- Participate in architectural discussions

REQUIRED QUALIFICATIONS
- 5+ years of professional Python development experience
- Expert knowledge of FastAPI, Django, or similar frameworks
- Strong understanding of SQL and NoSQL databases
- Experience with Docker and containerization
- Proficiency with Git and version control workflows
- Excellent problem-solving and communication skills
- Bachelor's degree in Computer Science or related field

PREFERRED QUALIFICATIONS
- Experience with Kubernetes or orchestration platforms
- Knowledge of AWS or cloud platforms
- Familiarity with Redis and caching strategies
- Experience with CI/CD pipelines
- Background in system design and architecture
- Open source contributions

TECHNICAL SKILLS REQUIRED
- Python (Expert)
- FastAPI or Django (Advanced)
- PostgreSQL or MySQL (Advanced)
- Docker (Intermediate)
- REST API Design (Advanced)
- Testing (Unit and Integration) (Advanced)

NICE TO HAVE
- Kubernetes experience
- AWS certification
- GraphQL knowledge
- Message brokers (RabbitMQ, Kafka)
- Async programming expertise

BENEFITS
- Competitive salary and equity
- Remote work flexibility
- Comprehensive health insurance
- Professional development budget
- Mentorship opportunities
- Collaborative team environment
"""
    },
    {
        "filename": "job_fullstack_engineer.txt",
        "content": """
JOB DESCRIPTION
Position: Full Stack Engineer
Company: ModernApp Inc.
Location: San Francisco, CA (Hybrid)
Salary: $100,000 - $140,000/year

ABOUT THE ROLE
Join our growing engineering team to build modern web applications.
You'll work across the full stack, from React frontends to Node.js backends.

RESPONSIBILITIES
- Develop responsive web applications using React
- Build scalable backend APIs with Node.js and Express
- Optimize database performance and queries
- Implement user authentication and authorization
- Deploy applications to cloud platforms
- Collaborate with product team on feature design
- Participate in code reviews and continuous improvement

REQUIRED QUALIFICATIONS
- 3+ years of full-stack web development experience
- Strong JavaScript/TypeScript skills
- Experience with React and modern frontend frameworks
- Backend development experience (Node.js, Python, or similar)
- Database experience (SQL and NoSQL)
- Proficiency with Git workflows
- Problem-solving and communication skills

PREFERRED QUALIFICATIONS
- Experience with GraphQL
- Cloud platform knowledge (AWS, Google Cloud, Azure)
- Docker and containerization experience
- CI/CD pipeline experience
- Agile/Scrum methodology experience
- Open source contributions

TECHNICAL SKILLS REQUIRED
- JavaScript/TypeScript (Expert)
- React (Advanced)
- Node.js/Express (Advanced)
- SQL and/or NoSQL (Intermediate)
- REST API Design (Advanced)
- HTML5 and CSS3 (Advanced)

NICE TO HAVE
- GraphQL experience
- AWS or GCP knowledge
- Docker/Kubernetes basics
- Testing frameworks (Jest, Mocha)
- Performance optimization skills

BENEFITS
- Competitive salary
- Stock options
- Health, dental, and vision insurance
- Flexible work hours
- Remote work options
- Professional development budget
- Collaborative team environment
"""
    },
    {
        "filename": "job_junior_developer.txt",
        "content": """
JOB DESCRIPTION
Position: Junior Software Developer
Company: StartupXYZ
Location: Remote
Salary: $60,000 - $80,000/year

ABOUT THE ROLE
We're building a supportive environment for junior developers to grow and learn.
You'll work on real projects, receive mentorship, and develop your career in tech.

RESPONSIBILITIES
- Assist in developing and maintaining web applications
- Write clean, well-documented code
- Participate in code reviews and learn from feedback
- Test code and fix bugs
- Work with senior developers on feature implementation
- Contribute to team documentation
- Learn new technologies and best practices

REQUIRED QUALIFICATIONS
- Bachelor's degree in Computer Science or related field (or bootcamp equivalent)
- Knowledge of at least one programming language (Python, JavaScript, Java, etc.)
- Basic understanding of web development concepts
- Familiarity with version control (Git)
- Strong communication and teamwork skills
- Willingness to learn and grow

PREFERRED QUALIFICATIONS
- Portfolio of personal projects
- Internship or real-world development experience
- Frontend framework knowledge (React, Vue, Angular)
- Database experience (SQL, MongoDB)
- Basic understanding of APIs and REST
- Open source contributions

TECHNICAL SKILLS DESIRED
- Programming (any one language)
- Web development basics
- Git and version control
- HTML/CSS (for web development roles)
- Problem-solving basics

NICE TO HAVE
- Full-stack project experience
- Docker basics
- Testing knowledge
- Agile methodology experience
- Multiple programming languages

BENEFITS
- Competitive entry-level salary
- Mentorship from senior developers
- Learning and development budget
- Remote work flexibility
- Collaborative team culture
- Career growth opportunities
- Casual work environment
- Health insurance

ABOUT US
We're a growing startup committed to building inclusive teams and supporting talent development.
We provide structured mentorship, code reviews, and opportunities to work on meaningful projects.
"""
    },
]

def create_directories() -> None:
    """Create necessary directories for test data."""
    TEST_DATA_DIR.mkdir(exist_ok=True)
    TEST_RESUMES_DIR.mkdir(exist_ok=True)
    TEST_JOBS_DIR.mkdir(exist_ok=True)
    print(f"✓ Created directories: {TEST_DATA_DIR}")


def generate_resumes() -> List[str]:
    """Generate sample resume files."""
    resume_paths = []
    print("\nGenerating Sample Resumes:")
    print("-" * 50)
    
    for resume in SAMPLE_RESUMES:
        filepath = TEST_RESUMES_DIR / resume["filename"]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(resume["content"].strip())
        resume_paths.append(str(filepath))
        print(f"✓ {resume['filename']}")
        print(f"  Path: {filepath}")
    
    return resume_paths


def generate_jobs() -> List[str]:
    """Generate sample job description files."""
    job_paths = []
    print("\nGenerating Sample Job Descriptions:")
    print("-" * 50)
    
    for job in SAMPLE_JOBS:
        filepath = TEST_JOBS_DIR / job["filename"]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(job["content"].strip())
        job_paths.append(str(filepath))
        print(f"✓ {job['filename']}")
        print(f"  Path: {filepath}")
    
    return job_paths


def create_api_test_script() -> None:
    """Create a shell script for automated API testing."""
    script_content = '''#!/bin/bash
# Automated API Testing Script
# Usage: bash test_data/run_api_tests.sh

set -e

USER_ID="test-user-$(date +%s)"
BASE_URL="http://localhost:8000/api/v1"

echo "================================"
echo "Resume Screening API Test Suite"
echo "================================"
echo "User ID: $USER_ID"
echo ""

# Color codes
RED='\\033[0;31m'
GREEN='\\033[0;32m'
YELLOW='\\033[1;33m'
NC='\\033[0m' # No Color

# Test health check
echo -e "${YELLOW}Testing Health Check...${NC}"
HEALTH=$(curl -s $BASE_URL/system/health | jq -r '.status')
if [ "$HEALTH" == "ok" ]; then
    echo -e "${GREEN}✓ Health check passed${NC}"
else
    echo -e "${RED}✗ Health check failed${NC}"
    exit 1
fi

# Upload resumesecho -e "${YELLOW}\\nUploading Resumes...${NC}"
RESUME_IDS=()
for resume_file in test_data/resumes/*.txt; do
    echo "  Uploading: $(basename $resume_file)"
    RESUME_ID=$(curl -s -X POST $BASE_URL/resumes/upload \\
      -H "X-User-Id: $USER_ID" \\
      -F "file=@$resume_file" | jq -r '.id')
    RESUME_IDS+=("$RESUME_ID")
    echo -e "  ${GREEN}✓ ID: ${RESUME_ID:0:8}...${NC}"
done

# Upload job
echo -e "${YELLOW}\\nUploading Job Description...${NC}"
JOB_FILE="test_data/jobs/job_senior_python_developer.txt"
JOB_ID=$(curl -s -X POST $BASE_URL/job/upload \\
  -H "X-User-Id: $USER_ID" \\
  -F "file=@$JOB_FILE" | jq -r '.id')
echo -e "${GREEN}✓ Job ID: ${JOB_ID:0:8}...${NC}"

# Run matching
echo -e "${YELLOW}\\nRunning Matching Algorithm...${NC}"
CANDIDATE_IDS=$(printf '"%s",' "${RESUME_IDS[@]}" | sed 's/,$//')
MATCH_RESULT=$(curl -s -X POST $BASE_URL/match/run \\
  -H "X-User-Id: $USER_ID" \\
  -H "Content-Type: application/json" \\
  -d "{\"job_id\": \"$JOB_ID\", \"candidate_ids\": [$CANDIDATE_IDS]}")

MATCH_COUNT=$(echo "$MATCH_RESULT" | jq '.results | length')
echo -e "${GREEN}✓ Matched $MATCH_COUNT candidates${NC}"

# Get ranked candidates
echo -e "${YELLOW}\\nGetting Ranked Candidates...${NC}"
RANKED=$(curl -s "$BASE_URL/match/candidates?job_id=$JOB_ID" \\
  -H "X-User-Id: $USER_ID")
echo "$RANKED" | jq '.results[] | {candidate_id: .candidate_id, aggregate_score: .aggregate_score}' | head -20
echo -e "${GREEN}✓ Retrieved ranked candidates${NC}"

echo -e "\\n${GREEN}================================${NC}"
echo -e "${GREEN}All tests completed successfully!${NC}"
echo -e "${GREEN}================================${NC}"

# Save IDs for manual testing
echo ""
echo "For manual testing, use these IDs:"
echo "USER_ID=$USER_ID"
echo "JOB_ID=$JOB_ID"
echo "RESUME_IDS=(${RESUME_IDS[@]})"
'''
    
    script_path = TEST_DATA_DIR / "run_api_tests.sh"
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(script_content)
    
    # Make executable
    os.chmod(script_path, 0o755)
    print(f"\n✓ Created: {script_path}")


def create_readme() -> None:
    """Create README for test data directory."""
    readme_content = '''# Test Data for Resume Screening Platform

This directory contains sample data for testing the Resume Screening API.

## Contents

### Resumes (`resumes/`)
- `resume_alice_python.txt` - 5-year Python developer with FastAPI experience
- `resume_bob_fullstack.txt` - 4-year full-stack developer (React + Node.js)
- `resume_carol_junior.txt` - Recent graduate, junior developer
- `resume_david_devops.txt` - 6-year DevOps engineer, Kubernetes expert
- `resume_emma_datascience.txt` - 3-year ML engineer with NLP specialization

### Jobs (`jobs/`)
- `job_senior_python_developer.txt` - Senior Python Developer position
- `job_fullstack_engineer.txt` - Full-stack engineer position
- `job_junior_developer.txt` - Junior developer position

## Quick Start

### Option 1: Manual Testing

1. **Health Check**
```bash
curl http://localhost:8000/api/v1/system/health
```

2. **Upload Resume**
```bash
curl -X POST http://localhost:8000/api/v1/resumes/upload \\
  -H "X-User-Id: test-user" \\
  -F "file=@resumes/resume_alice_python.txt"
```

3. **Upload Job**
```bash
curl -X POST http://localhost:8000/api/v1/job/upload \\
  -H "X-User-Id: test-user" \\
  -F "file=@jobs/job_senior_python_developer.txt"
```

4. **Run Matching**
```bash
curl -X POST http://localhost:8000/api/v1/match/run \\
  -H "X-User-Id: test-user" \\
  -H "Content-Type: application/json" \\
  -d '{"job_id": "<job_id>", "candidate_ids": ["<resume_id>"]}'
```

### Option 2: Automated Testing

Run the provided test script:
```bash
bash run_api_tests.sh
```

This will:
- Upload all 5 resumes
- Upload one job description
- Run the matching algorithm
- Display ranked results

## Expected Results

### Alice Johnson vs Senior Python Developer
- **Expected Score**: ~0.90 (highly qualified)
- **Strengths**: Extensive Python and FastAPI experience, leadership
- **Gaps**: None significant

### Bob Smith vs Senior Python Developer
- **Expected Score**: ~0.65 (moderate match)
- **Strengths**: Backend experience with JavaScript/Node.js
- **Gaps**: Limited Python experience

### Carol Williams vs Senior Python Developer
- **Expected Score**: ~0.35 (not qualified)
- **Reason**: Too junior, insufficient Python experience

### David Kumar vs Senior Python Developer
- **Expected Score**: ~0.45 (misaligned)
- **Reason**: DevOps role, not development focused

### Emma Brown vs Senior Python Developer
- **Expected Score**: ~0.50 (moderate mismatch)
- **Reason**: ML focus rather than backend development

## Using with Postman

1. Open Postman
2. Import the collection from project root
3. Set environment variable: `base_url=http://localhost:8000`
4. Use endpoint: `POST /resumes/upload`
5. Select form-data and upload from `test_data/resumes/`

## API Testing Guide

For comprehensive API testing guide, see: `../API_TESTING_GUIDE.md`

## Troubleshooting

**"File not found"**: Ensure you're running commands from project root directory

**"400 Bad Request"**: Verify file format is correct (.txt files)

**"User not found"**: Check X-User-Id header is included in all requests

**Matching fails**: Ensure both resume and job are uploaded before running /match/run

## License

Test data is for internal testing purposes only.
'''
    
    readme_path = TEST_DATA_DIR / "README.md"
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"✓ Created: {readme_path}")


def main():
    """Main execution function."""
    print("\n" + "=" * 60)
    print("TEST DATA GENERATOR - Resume Screening Platform")
    print("=" * 60)
    
    try:
        # Create directories
        create_directories()
        
        # Generate files
        resume_paths = generate_resumes()
        job_paths = generate_jobs()
        
        # Create automation script
        create_api_test_script()
        
        # Create README
        create_readme()
        
        # Summary
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"✓ Resumes Generated: {len(resume_paths)}")
        print(f"✓ Jobs Generated: {len(job_paths)}")
        print(f"✓ Output Directory: {TEST_DATA_DIR}")
        
        print("\n" + "NEXT STEPS" + "\n" + "-" * 60)
        print("1. Start API (if not running):")
        print("   docker-compose up -d")
        
        print("\n2. Test manually:")
        print("   curl -X POST http://localhost:8000/api/v1/resumes/upload \\")
        print("     -H 'X-User-Id: test-user' \\")
        print("     -F 'file=@test_data/resumes/resume_alice_python.txt'")
        
        print("\n3. Or run automated tests:")
        print("   bash test_data/run_api_tests.sh")
        
        print("\n4. See detailed guide:")
        print("   cat API_TESTING_GUIDE.md")
        
        print("\n" + "=" * 60)
        print("✓ Test data generation complete!")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    main()
