# 🛠️ Moment Intelligence - Comprehensive Installation & Operations Guide

This document provides a complete, step-by-step installation guide for setting up, configuring, running, and troubleshooting the **Moment Intelligence** AI-powered Movement Analysis Platform on Windows, Linux, and macOS.

---

## 📋 Table of Contents
1. [Prerequisites](#1-prerequisites)
2. [Project Architecture](#2-project-architecture)
3. [Backend Setup (FastAPI + MediaPipe)](#3-backend-setup-fastapi--mediapipe)
4. [Frontend Setup (Next.js 15 + React 19)](#4-frontend-setup-nextjs-15--react-19)
5. [Database & Storage Configuration](#5-database--storage-configuration)
6. [Docker Deployment](#6-docker-deployment)
7. [Running Automated Tests](#7-running-automated-tests)
8. [Troubleshooting Guide](#8-troubleshooting-guide)

---

## 1. Prerequisites

Before installing, ensure the following software is installed on your system:

| Component | Minimum Required Version | Recommended |
|---|---|---|
| **Python** | 3.10+ (Tested on 3.12) | 3.12.x |
| **Node.js** | 18.0+ (Tested on 24.16) | 20.x or 24.x |
| **npm** | 9.0+ | 10.x+ |
| **Git** | 2.30+ | Latest |
| **Docker & Docker Compose** | 20.10+ (Optional for containers) | Latest |

---

## 2. Project Architecture

```
d:/MomentIntelligence/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point & CORS
│   │   ├── api/v1/              # REST Endpoints (Auth, Videos, Reports)
│   │   ├── ai/                  # Pose Extractor, Angle Calculator, Analytics, Visualizer
│   │   ├── services/            # Business Logic & Storage Providers
│   │   ├── db/                  # SQLAlchemy ORM Models (User, Video, AnalysisReport)
│   │   ├── core/                # Configuration, JWT Security, DB Engine
│   │   └── utils/               # Portable H.264 FFmpeg Video Converter
│   ├── tests/                   # Pytest AI Engine & API Test Suite
│   ├── requirements.txt         # Python Dependencies
│   └── Dockerfile               # Backend Docker Container
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js 15 App Router Pages
│   │   ├── components/          # Video Overlay Player, Angle Chart, Landmark Inspector
│   │   ├── lib/                 # Axios Client & API Endpoints
│   │   └── types/               # TypeScript Definitions
│   ├── package.json             # Next.js 15 Dependencies
│   └── Dockerfile               # Frontend Docker Container
├── docker-compose.yml           # Unified Stack (PostgreSQL + FastAPI + Next.js 15)
├── README.md                    # Platform Overview
└── INSTALLATION.md              # Installation & Operations Guide
```

---

## 3. Backend Setup (FastAPI + MediaPipe)

### Step 3.1: Navigate to Backend Directory
```powershell
cd d:\MomentIntelligence\backend
```

### Step 3.2: Create and Activate Virtual Environment
- **Windows (PowerShell)**:
  ```powershell
  & "C:\Users\VAMSHI\AppData\Local\Programs\Python\Python312\python.exe" -m venv venv
  .\venv\Scripts\activate
  ```
- **Linux / macOS**:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Step 3.3: Install Python Dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install imageio imageio-ffmpeg
```

### Step 3.4: Launch FastAPI Server
```powershell
python -m uvicorn app.main:app --reload --port 8000
```
- **Interactive Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **OpenAPI JSON Schema**: [http://localhost:8000/api/v1/openapi.json](http://localhost:8000/api/v1/openapi.json)

---

## 4. Frontend Setup (Next.js 15 + React 19)

### Step 4.1: Navigate to Frontend Directory
```powershell
cd d:\MomentIntelligence\frontend
```

### Step 4.2: Install Node Dependencies
```powershell
npm install --legacy-peer-deps
```

### Step 4.3: Launch Next.js Development Server
```powershell
npm run dev
```
- **Web Application URL**: [http://localhost:3000](http://localhost:3000)

---

## 5. Database & Storage Configuration

### Local Development (Default)
- **Database**: SQLite (automatically created at `backend/moment_intelligence.db`).
- **File Storage**: Local filesystem (stored under `backend/media/uploads` and `backend/media/processed`).

### Production Setup (PostgreSQL + AWS S3)
To enable PostgreSQL and AWS S3 storage, update `backend/app/core/config.py` or set environment variables:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgrespassword@localhost:5432/moment_intelligence
STORAGE_TYPE=s3
S3_BUCKET_NAME=my-moment-intelligence-bucket
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
```

---

## 6. Docker Deployment

To build and run the complete enterprise stack (PostgreSQL + FastAPI Backend + Next.js 15 Frontend) with a single command:

```powershell
cd d:\MomentIntelligence
docker-compose up --build
```

Access services at:
- **Frontend App**: `http://localhost:3000`
- **Backend API**: `http://localhost:8000`
- **PostgreSQL Database**: `localhost:5432`

---

## 7. Running Automated Tests

### Run Backend Pytest Suite
```powershell
cd d:\MomentIntelligence\backend
python -m pytest tests
```

### Run End-to-End Sample Movement Pipeline Test
```powershell
cd d:\MomentIntelligence\backend
python test_e2e_sample.py
```

### Run Frontend Type Checker & Linting
```powershell
cd d:\MomentIntelligence\frontend
npx tsc --noEmit
```

---

## 8. Troubleshooting Guide

### Q1: `[WinError 10013] An attempt was made to access a socket in a way forbidden by its access permissions`
- **Cause**: Port 8000 is already in use by another running uvicorn process.
- **Fix**: Stop existing Python server processes before starting uvicorn:
  ```powershell
  Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
  ```

### Q2: Video plays blank/black in web browser
- **Cause**: Raw OpenCV `mp4v` codec is incompatible with HTML5 `<video>` tags.
- **Fix**: Ensure `imageio-ffmpeg` is installed (`pip install imageio imageio-ffmpeg`). `ffmpeg_utils.py` automatically converts overlay videos to web-compatible **H.264 (`avc1`)** format.

### Q3: Post-login redirect bounces back to login page
- **Cause**: Trailing slash mismatch on HTTP requests (`GET /api/v1/videos` vs `/api/v1/videos/`) stripping JWT authorization headers on 307 redirects.
- **Fix**: Resolved by configuring dual route handlers `@router.get("")` and `@router.get("/")` in `videos.py`.
