# 🏃 Moment Intelligence - AI Movement Analysis Platform

**Moment Intelligence** is an enterprise-grade AI-powered Movement Analysis Platform that analyzes general human movement, athletic performance, ergonomic posture, and biomechanics from uploaded videos using 3D pose estimation, vector geometry, and computer vision.

---

> 📄 **Complete Master Documentation**: For full API endpoint schemas, architecture diagrams, and feature descriptions, see **[PROJECT_MASTER_DOCUMENTATION.md](file:///d:/MomentIntelligence/PROJECT_MASTER_DOCUMENTATION.md)**.

---

## 🌟 Key Features

### 1. 33 Body Landmark Pose Estimation & AI Kinematics
- Frame-by-frame 2D normalized & 3D world space body landmark extraction using **MediaPipe Pose**.
- Sub-pixel precision keypoint tracking for head, shoulders, elbows, wrists, hips, knees, ankles, and feet.

### 2. 3D Vector Geometry Joint Angle Engine
- Calculates real-time 3D spatial vector angles for:
  - **Left & Right Knee Flexion** ($Hip \to Knee \to Ankle$)
  - **Left & Right Elbow Extension** ($Shoulder \to Elbow \to Wrist$)
  - **Left & Right Hip Flexion** ($Shoulder \to Hip \to Knee$)
  - **Left & Right Shoulder Extension** ($Hip \to Shoulder \to Elbow$)

### 3. 4-Factor Movement Analytics & Automated AI Reports
- **Stability Score**: Evaluates core Center-of-Mass (hip midpoint) velocity dispersion and trunk sway jitter.
- **Balance Score**: Evaluates horizontal shoulder and hip axis tilt relative to ground plane.
- **Symmetry Score**: Compares Left vs Right limb kinematic synchronization ($100 - \text{mean}(|\theta_{\text{L}} - \theta_{\text{R}}|)$).
- **Mobility Score**: Evaluates dynamic active Range of Motion (RoM) against normative biomechanical limits.
- Generates structured JSON reports containing executive summaries, automated observations, and actionable recommendations.

### 4. Real-Time On-Video Correctness & AR Guidance Overlay
- **Color-Coded Skeleton & Keypoints**: **Neon Green** for correct execution vs **Vibrant Red** for posture collapse or misaligned form.
- **Direct Head & Knee Status Banners**: `HEAD: CORRECT [✓]`, `L-KNEE: 135° [OK]`, `R-KNEE: CAVING / ADJUST [X]`.
- **AR Parking-Guideline Direction Arrows**: Draws red directional arrow rays (`CORRECT DIRECTION ➔`) pointing toward target posture guidelines.
- **Live Posture Checklist Overlay**: Top-left HUD panel showing real-time checks for Head Position, Knee Movement, and Overall Form.

### 5. Next.js 15 Interactive Dashboard & 33 Landmark Inspector
- **Synced Video Player**: Instant tab switching between **Pose Overlay Video** and **Original Source Stream**.
- **Recharts Dynamic Graph**: Interactive time-series joint angle line charts with joint filter toggles.
- **33 Body Landmark Inspector**: Searchable coordinate table displaying 2D/3D $(X, Y, Z)$ coordinates, pixel positions $(P_x, P_y)$, and visibility confidence.

---

## 🏗️ Tech Stack

```
 Frontend                     Backend                      AI Engine
┌─────────────────────────┐  ┌─────────────────────────┐  ┌─────────────────────────┐
│ • Next.js 15 App Router │  │ • FastAPI (Python 3.12) │  │ • MediaPipe Pose 33     │
│ • React 19 / TypeScript │  │ • Clean Architecture    │  │ • OpenCV Computer Vision│
│ • Tailwind CSS          │  │ • SQLAlchemy 2.0 Async  │  │ • NumPy & SciPy Math    │
│ • Recharts Graphs       │  │ • JWT Auth / bcrypt     │  │ • Portable H.264 FFmpeg │
└─────────────────────────┘  └─────────────────────────┘  └─────────────────────────┘
```

---

## ⚡ Quick Start

For detailed step-by-step setup guides, troubleshooting, and configuration options, see **[INSTALLATION.md](file:///d:/MomentIntelligence/INSTALLATION.md)**.

### 1. Start Backend Server
```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Start Frontend Server
```powershell
cd frontend
npm run dev
```
- **Web Dashboard**: [http://localhost:3000](http://localhost:3000)

### 3. Docker Deployment
```powershell
docker-compose up --build
```
