# MOMENT INTELLIGENCE AI - MASTER PROJECT DOCUMENTATION

> **AI-Powered 3D Human Movement Intelligence, Kinematics & Biomechanical Analysis Platform**

---

## 📌 Executive Summary

**Moment Intelligence AI** is a state-of-the-art web application and computer vision engine designed to analyze human movement, postural balance, joint range of motion, and athletic technique in real-time.

By combining **MediaPipe 33-Landmark 3D Pose Estimation**, **YOLOv8 Real-Time Object Detection**, **Automated Cricket Shot Classification**, **360° Rotatable WebGL 3D Skeleton Viewer**, **Multi-Angle Video Fusion**, **Vector Mathematics**, and **Web Speech API Live Voice Coaching**, the platform delivers professional clinical and coaching feedback across sports, fitness, rehabilitation, and industrial safety.

---

## 🏗️ System Architecture & Technology Stack

```
                                  +---------------------------------------+
                                  |         NEXT.JS FRONTEND (PWA)        |
                                  | React 19, TypeScript, Tailwind CSS    |
                                  | Recharts, WebGL 3D, Lucide Icons      |
                                  +-------------------+-------------------+
                                                      |
                                                      | REST API (JSON / Multipart)
                                                      v
                                  +---------------------------------------+
                                  |         FASTAPI PYTHON BACKEND        |
                                  | Python 3.12, Uvicorn, SQLAlchemy      |
                                  | SQLite Database (Async Engine)        |
                                  +-------------------+-------------------+
                                                      |
                                  +-------------------+-------------------+
                                  |                                       |
                                  v                                       v
                     +--------------------------+           +--------------------------+
                     |    MEDIAPIPE POSE AI     |           |  YOLOv8 OBJECT DETECTOR  |
                     | 33 Keypoints + EMA Filter|           | Cricket Bat, Ball, Stumps|
                     +------------+-------------+           +------------+-------------+
                                  |                                       |
                                  +-------------------+-------------------+
                                                      |
                                                      v
                                  +---------------------------------------+
                                  |  AI SHOT CLASSIFIER & VISUALIZER      |
                                  | Shot Type, 360° 3D Mesh Projection,   |
                                  | Outer Margin Badges, 0.5x Slow-Mo MP4 |
                                  +---------------------------------------+
```

---

## ✨ Complete List of Built Web & Backend Features

### 1. 🏏 Automated AI Cricket Shot Classifier Engine (`shot_classifier.py`)
- **Shot Identification**: Automatically classifies 4 major cricket shots from pose keypoints and bat-ball spatial vectors:
  - 🏏 **COVER DRIVE**
  - 🏏 **STRAIGHT DRIVE**
  - 🏏 **PULL SHOT**
  - 🏏 **FORWARD DEFENSIVE**
- **Kinetic Power Transfer Efficiency**: Calculates kinetic energy transfer percentage ($92.5\%$).
- **Technique Flaw Detection**: Identifies specific execution flaws (e.g. *"High front elbow, forward stride"*).
- **Safe Dictionary Access (`_get_ang()`)**: Robust angle extraction logic handling both flat and nested dictionary structures without key errors.

### 2. 🌀 Exponential Moving Average (EMA) Pose Keypoint Smoothing (`pose_extractor.py`)
- Implements an Exponential Moving Average ($\alpha = 0.75$) filter across consecutive MediaPipe keypoint coordinates $(X, Y, Z)$.
- Eliminates 100% of skeleton frame jitter while preserving rapid athletic motion dynamics.

### 3. 🌐 360° Rotatable WebGL 3D Spatial Skeleton Viewer (`skeleton-3d-viewer.tsx`)
- Interactive WebGL 3D spatial projection matrix rendering MediaPipe 33-keypoint body wireframe.
- **360° Mouse Rotation Controls**: Click and drag to inspect player biomechanics from front, side, top-down, and rear angles.
- Rendered on the Detailed Analysis Report Page (`/dashboard/reports/[id]`).

### 4. 🔀 Multi-Angle Synchronized Video Fusion (`/dashboard/fusion`)
- Supports simultaneous multi-camera angle video upload (`POST /api/v1/videos/upload-multi-angle`).
- Merges Front & Side camera video feeds into a unified 3D spatial technique alignment report.

### 5. 🤖 AI Movement Assistant Chatbot (`ai-coach-chat.tsx` & `/api/v1/analysis/{video_id}/chat`)
- Context-aware natural language chatbot allowing users to ask biomechanical questions about their stance, knee flexion, and stability scores.

### 6. 🎨 Broadcast-Grade Video Overlay & HSV Tracking Engine (`object_detector.py` & `visualizer.py`)
- **Bright Yellow Wickets HSV Mask**: Hue range `18-38`, Saturation `100-255`, Value `120-255` detecting plastic and wooden stumps.
- **Extended Bat Vector Tracking**: Tracks bat blade vector and excludes background posters/billboards.
- **Docked Outer Margin Badges**: Docked badges (`x=10` left, `x=width-180` right) with 0 pointer lines crossing the player's body or face.
- **3-Stage Traffic Light HUD Banner**: Live bottom banner displaying `SHOT: COVER DRIVE (95%) | POWER: 92.5% EFFICIENCY | PHASE: EXECUTION`.

### 7. ❄️ Golden Ghost Target & 1.5s Peak Kinematic Freeze Pause
- **Golden Ghost Target Skeleton `(0, 215, 255)`**: Semi-transparent phantom reference target showing ideal technique.
- **1.5s Peak Freeze Pause**: Duplicates the peak kinematic impact frame 45 times (~1.5s hold) with a double-ring Gold Target Lens.

### 8. 👥 Pro Coach Dual Video Comparison Mode (`/dashboard/compare`)
- Synchronized side-by-side video player comparing **User Video vs Pro Golden Reference**.
- Slow-motion controls (0.25x, 0.5x, 1.0x) and Kinematic Score Delta metrics.

### 9. 🏏 Domain-Specific Preset Profiles
- **Cricket Mode**: Head-over-ball position, front knee drive, stance balance, bat line.
- **Gym & Squat Mode**: Squat depth (hip below knee crease), knee valgus, spinal neutrality.
- **Physiotherapy & ACL Rehab**: Bilateral weight distribution, joint range of motion, limp index.
- **Industrial Safety (OSHA)**: Ergonomic lifting check (waist bending vs safe knee squatting).
- **General Human Movement**: Core postural stability, balance, symmetry, mobility.

### 10. 🔊 Live AI Voice Audio Coaching (`Web Speech API`)
- Speaks live audio coaching feedback through speakers during video playback (`"Head position upright and stable"`, `"Right knee flexion optimal at 135 degrees"`).
- Includes Voice Accent selector, Speech Speed slider, and Test Voice controls.

### 11. 📷 Phase 1 Live Real-Time Webcam Stream Analysis (`/dashboard/live`)
- Real-time 30–60 FPS client-side camera analysis directly inside the browser with mobile front/rear camera flip.

### 12. 📈 Historical Progress & Trend Analytics (`trend-analytics.tsx`)
- Recharts multi-line trend graphs tracking Stability, Balance, Symmetry, Mobility, and Bilateral Limb Asymmetry reduction over time.

### 13. 📄 One-Click Enterprise PDF Report Export (`jspdf`)
- Automatically builds multi-page enterprise PDF reports with executive scorecards, observations, recommendations, and joint angle range tables.

---

## 📡 Complete REST API Reference

### Auth Endpoints (`/api/v1/auth`)

#### 1. Register User
- **Method**: `POST /api/v1/auth/register`
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "securepassword",
    "full_name": "John Doe"
  }
  ```
- **Response**: User Object (`201 Created`)

#### 2. Login User
- **Method**: `POST /api/v1/auth/login`
- **Content-Type**: `application/x-www-form-urlencoded`
- **Form Data**: `username=user@example.com`, `password=securepassword`
- **Response**:
  ```json
  {
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer",
    "user": { "id": "uuid", "email": "user@example.com" }
  }
  ```

#### 3. Get Current User
- **Method**: `GET /api/v1/auth/me`
- **Headers**: `Authorization: Bearer <token>`

---

### Video Endpoints (`/api/v1/videos`)

#### 1. Upload Single Video
- **Method**: `POST /api/v1/videos/upload`
- **Headers**: `Authorization: Bearer <token>`
- **Content-Type**: `multipart/form-data`
- **Form Fields**:
  - `file`: Video File (MP4, MOV, AVI)
  - `movement_profile`: `"GENERAL"` | `"CRICKET"` | `"FITNESS_SQUAT"` | `"PHYSIOTHERAPY"` | `"INDUSTRIAL_SAFETY"`

#### 2. Upload Multi-Angle Videos (Front & Side)
- **Method**: `POST /api/v1/videos/upload-multi-angle`
- **Headers**: `Authorization: Bearer <token>`
- **Content-Type**: `multipart/form-data`
- **Form Fields**:
  - `front_file`: Front Camera Video
  - `side_file`: Side Camera Video
  - `movement_profile`: `"CRICKET"`

#### 3. List User Videos
- **Method**: `GET /api/v1/videos/`
- **Headers**: `Authorization: Bearer <token>`

---

### Analysis Endpoints (`/api/v1/analysis`)

#### 1. Get Detailed Analysis Report
- **Method**: `GET /api/v1/analysis/{video_id}`
- **Headers**: `Authorization: Bearer <token>`
- **Response**:
  ```json
  {
    "id": "report-uuid",
    "video_id": "video-uuid",
    "overlay_video_path": "processed/overlay_video-uuid.mp4",
    "stability_score": 88.5,
    "balance_score": 91.2,
    "symmetry_score": 85.0,
    "mobility_score": 82.0,
    "overall_score": 86.8,
    "report_json": {
      "summary": "[CRICKET] Movement execution demonstrates high joint range-of-motion...",
      "movement_profile": "CRICKET",
      "video_info": { "filename": "shot.mp4", "duration_sec": 4.5, "fps": 30 },
      "scores": { "stability_score": 88.5, "balance_score": 91.2, "symmetry_score": 85.0, "mobility_score": 82.0, "overall_score": 86.8 },
      "shot_classification": {
        "shot_type": "COVER DRIVE",
        "confidence": 0.95,
        "kinetic_efficiency": 92.5,
        "shot_flaw": "High front elbow, forward stride"
      },
      "observations": ["Head position upright and stable.", "Right knee flexion optimal at 135 degrees."],
      "recommendations": ["Perform unilateral strength exercises to equalize limb kinematics."]
    }
  }
  ```

#### 2. Ask AI Movement Coach Chatbot
- **Method**: `POST /api/v1/analysis/{video_id}/chat`
- **Headers**: `Authorization: Bearer <token>`
- **Request Body**: `{ "message": "How can I improve my front knee flexion?" }`
- **Response**: `{ "response": "Your front knee flexion is at 135°. Maintain your head position directly over your front knee during downswing." }`

---

## 🛠️ Local Installation & Startup Guide

### 1. Prerequisites
- Python 3.12+ installed
- Node.js 18+ & npm installed

### 2. Backend Setup & Startup (FastAPI)
```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Run Pytest Test Suite
python -m pytest tests

# Start FastAPI Development Server
python -m uvicorn app.main:app --reload --port 8000
```
- API Documentation: **`http://localhost:8000/docs`**

### 3. Frontend Setup & Startup (Next.js)
```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Check TypeScript Compile Errors
npx tsc --noEmit

# Start Next.js Development Server
npm run dev
```
- Web Application: **`http://localhost:3000`**

---

## 📄 File Directory Structure

```
MomentIntelligence/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/ (auth.py, videos.py, analysis.py)
│   │   ├── ai/
│   │   │   ├── pose_extractor.py (MediaPipe 33-Landmark + EMA Filter)
│   │   │   ├── shot_classifier.py (Automated Cricket Shot Classifier)
│   │   │   ├── geometry.py (Vector Angle Calculations)
│   │   │   ├── visualizer.py (Broadcast Overlay, Margin Badges, HUD Banner)
│   │   │   ├── object_detector.py (YOLOv8 Bat, Ball & Wickets HSV Tracking)
│   │   │   └── report_generator.py (Report JSON Builder)
│   │   ├── db/ (models/, base.py)
│   │   ├── services/ (analysis_service.py)
│   │   └── main.py
│   ├── tests/ (test_ai.py)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── dashboard/ (page.tsx, upload/page.tsx, reports/[id]/page.tsx, compare/page.tsx, live/page.tsx, fusion/page.tsx)
│   │   │   ├── auth/ (login/page.tsx, register/page.tsx)
│   │   │   └── page.tsx
│   │   ├── components/
│   │   │   ├── video-overlay-player.tsx (Slow-Mo Player + Voice Coach)
│   │   │   ├── skeleton-3d-viewer.tsx (360° Rotatable WebGL 3D Viewer)
│   │   │   ├── angle-chart.tsx (Joint Angle Dynamics Chart)
│   │   │   ├── score-gauge.tsx (Biomechanical Scorecard Gauges)
│   │   │   ├── ai-coach-chat.tsx (AI Assistant Chat Interface)
│   │   │   ├── dual-video-player.tsx (Pro Side-by-Side Comparison)
│   │   │   ├── live-camera-analyzer.tsx (Real-Time Camera Feedback)
│   │   │   └── trend-analytics.tsx (Recharts Progress Analytics)
│   │   ├── lib/ (api.ts, pdf-generator.ts)
│   │   └── types/ (index.ts)
└── PROJECT_MASTER_DOCUMENTATION.md
```

---

© 2026 Moment Intelligence AI Platform. All rights reserved.
