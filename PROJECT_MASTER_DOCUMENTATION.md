# MOMENT INTELLIGENCE AI - MASTER PROJECT DOCUMENTATION

> **AI-Powered 3D Human Movement Intelligence, Kinematics & Biomechanical Analysis Platform**

---

## 📌 Executive Summary

**Moment Intelligence AI** is a state-of-the-art web application and computer vision engine designed to analyze human movement, postural balance, joint range of motion, and athletic technique in real-time.

By combining **MediaPipe 33-Landmark 3D Pose Estimation**, **YOLOv8 Real-Time Object Detection**, **Vector Mathematics**, and **Web Speech API Live Voice Coaching**, the platform delivers professional clinical and coaching feedback across sports, fitness, rehabilitation, and industrial safety.

---

## 🏗️ System Architecture & Technology Stack

```
                                  +---------------------------------------+
                                  |         NEXT.JS FRONTEND (PWA)        |
                                  | React 19, TypeScript, Tailwind CSS    |
                                  | Recharts, Lucide Icons, jsPDF         |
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
                     | 33 Body Keypoints (X,Y,Z)|           | Cricket Bat, Ball, Stumps|
                     +------------+-------------+           +------------+-------------+
                                  |                                       |
                                  +-------------------+-------------------+
                                                      |
                                                      v
                                  +---------------------------------------+
                                  |     OPENCV HYBRID VISUALIZER ENGINE    |
                                  | Color Skeleton, AR Arrow Overlay,     |
                                  | Golden Ghost Target, 0.5x Slow-Mo MP4 |
                                  +---------------------------------------+
```

---

## ✨ Complete List of Built Features

### 1. 🧬 3D MediaPipe Kinematic Pose Vector Geometry Engine
- Extracts 33 3D spatial keypoints per frame $(X, Y, Z, \text{Visibility})$.
- Computes exact joint angles for Left/Right Knees, Elbows, Hips, and Shoulders using 3D vector dot products.

### 2. 🤖 YOLOv8 Object Detector (Cricket Equipment Tracking)
- Real-time detection of **Cricket Bat** (`BAT`), **Cricket Ball** (`BALL`), and **Stumps** (`STUMPS`).
- Combined HSV Color & Contour Detector locates real white/red cricket balls on green pitch turf while excluding player white pads/shoes.

### 3. 🎨 Broadcast-Grade Video Overlay & Visual Correctness HUD
- **Color-Coded Skeleton**: Neon Green for correct posture, Vibrant Red for incorrect form.
- **Clean Outer Margin Badges**: Badges pushed to far-left and far-right margin columns with thin pointer lines (Zero player body overlap).
- **Target Delta Degree Guidance**: Displays live joint angle AND required degree adjustment (`L-Knee: 153°(-18°) [OK]`).
- **ESPN Style Curved Angle Arcs**: Curved degree arcs drawn at joints.
- **3-Stage Traffic Light Guidance HUD**: Displays `GREEN: PERFECT ZONE`, `AMBER: OPTIMIZING`, or `RED: CORRECTIVE NEEDED`.
- **Pro Match Rating Badge**: Displays live Pro Athlete Technique Match benchmark (`PRO MATCH: 94% GOLDEN`).

### 4. ❄️ Golden Ghost Target & 1.5s Peak Kinematic Freeze Pause
- **Golden Ghost Target Skeleton `(0, 215, 255)`**: Semi-transparent phantom reference target showing ideal technique.
- **1.5s Peak Freeze Pause**: Duplicates the peak kinematic frame 45 consecutive times (~1.5s hold) with a double-ring Gold Target Lens.

### 5. 🎞️ Smooth 0.5x Slow-Motion Encoding & 3-Second Correct Shot Replay Model
- **0.5x Slow Motion**: Overlay videos are automatically encoded in smooth half-speed slow motion for detailed inspection.
- **3-Second Correct Shot Guidance Replay**: Appends a 3-second `[CORRECT SHOT MODEL: PERFECT GOLDEN FORM]` sequence at the end of the video.

### 6. 👥 Pro Coach Dual Video Comparison Mode (`/dashboard/compare`)
- Synchronized side-by-side video player comparing **User Video vs Pro Golden Reference**.
- Slow-motion controls (0.25x, 0.5x, 1.0x) and Kinematic Score Delta metrics.

### 7. 🏏 Domain-Specific Preset Profiles
- **Cricket Mode**: Head-over-ball position, front knee drive, stance balance, bat line.
- **Gym & Squat Mode**: Squat depth (hip below knee crease), knee valgus, spinal neutrality.
- **Physiotherapy & ACL Rehab**: Bilateral weight distribution, joint range of motion, limp index.
- **Industrial Safety (OSHA)**: Ergonomic lifting check (waist bending vs safe knee squatting).
- **General Human Movement**: Core postural stability, balance, symmetry, mobility.

### 8. 🔊 Live AI Voice Audio Coaching (`Web Speech API`)
- Speaks live audio coaching feedback through speakers during video playback (`"Head position upright and stable"`, `"Right knee flexion optimal at 135 degrees"`).
- Includes Voice Accent selector, Speech Speed slider, and Test Voice controls.

### 9. 📷 Phase 1 Live Real-Time Webcam Stream Analysis (`/dashboard/live`)
- Real-time 30–60 FPS client-side camera analysis directly inside the browser with mobile front/rear camera flip.

### 10. 📈 Historical Progress & Trend Analytics (`TrendAnalytics`)
- Recharts multi-line trend graphs tracking Stability, Balance, Symmetry, Mobility, and Bilateral Limb Asymmetry reduction over time.

### 11. 📄 One-Click Enterprise PDF Report Export (`jspdf`)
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
- **Response**: Current User details.

---

### Video Endpoints (`/api/v1/videos`)

#### 1. Upload Video
- **Method**: `POST /api/v1/videos/upload`
- **Headers**: `Authorization: Bearer <token>`
- **Content-Type**: `multipart/form-data`
- **Form Fields**:
  - `file`: Video File (MP4, MOV, AVI)
  - `movement_profile`: `"GENERAL"` | `"CRICKET"` | `"FITNESS_SQUAT"` | `"PHYSIOTHERAPY"` | `"INDUSTRIAL_SAFETY"`
- **Response**:
  ```json
  {
    "id": "video-uuid",
    "original_filename": "cricket_cover_drive.mp4",
    "movement_profile": "CRICKET",
    "status": "PENDING",
    "created_at": "2026-08-04T09:00:00Z"
  }
  ```

#### 2. List User Videos
- **Method**: `GET /api/v1/videos/`
- **Headers**: `Authorization: Bearer <token>`
- **Response**: Array of Video Objects.

#### 3. Get Video Details
- **Method**: `GET /api/v1/videos/{video_id}`
- **Headers**: `Authorization: Bearer <token>`

---

### Analysis Endpoints (`/api/v1/analysis`)

#### 1. Get Analysis Report
- **Method**: `GET /api/v1/analysis/{video_id}/report`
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
      "observations": ["Head position upright and stable.", "Right knee flexion optimal at 135 degrees."],
      "recommendations": ["Perform unilateral strength exercises to equalize limb kinematics."],
      "joint_statistics": {
        "left_knee": { "min": 125.0, "max": 165.0, "mean": 138.5 }
      }
    }
  }
  ```

---

## 🛠️ Local Installation & Running Guide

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
│   │   ├── ai/ (pose_extractor.py, geometry.py, visualizer.py, object_detector.py, report_generator.py)
│   │   ├── db/ (models/, base.py)
│   │   ├── services/ (analysis_service.py)
│   │   └── main.py
│   ├── tests/ (test_ai.py)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/ (dashboard/page.tsx, upload/page.tsx, reports/[id]/page.tsx, compare/page.tsx, live/page.tsx)
│   │   ├── components/ (video-overlay-player.tsx, dual-video-player.tsx, trend-analytics.tsx, live-camera-analyzer.tsx)
│   │   ├── lib/ (api.ts, pdf-generator.ts)
│   │   └── types/ (index.ts)
└── PROJECT_MASTER_DOCUMENTATION.md
```

---

© 2026 Moment Intelligence AI Platform. All rights reserved.
