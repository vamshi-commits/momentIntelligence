# Moment Intelligence — AI Cricket Batting Coach & Biomechanics Platform
*Real-time video analysis and pure visual biomechanical feedback for cricket technique enhancement*

---

## Executive Summary & Core Objective
- **Problem**: Traditional cricket coaching relies on text heavy summaries or human observation, which players struggle to visualize during physical practice.
- **Solution**: Moment Intelligence provides an AI-powered computer vision platform that records, analyzes, and returns direct on-video visual feedback (arrows, skeletons, path overlays, heatmaps).
- **Core Value**: Zero reading required — players see their exact technical flaws overlaid on their actual swing video.

---

## Mobile Application Stack (React Native & Expo)
- **Framework**: React Native with Expo SDK 52 (TypeScript).
- **Camera Integration**: Expo Camera (`RECORD_AUDIO` & video capture enabled).
- **Video Playback**: `expo-video` for smooth overlay video rendering.
- **API Communication**: Custom `api.ts` module powered by Axios.
- **Integrated Handler**: `uploadAndGetOverlay()` handles single-call upload, status polling, and instant playback URL resolution.

---

## Web & AI Backend Architecture (FastAPI)
- **API Layer**: FastAPI (Python 3.12) running async routes with Uvicorn.
- **Database Layer**: PostgreSQL managed via SQLAlchemy (async session handling).
- **Authentication**: JWT-based security (`/auth/login` and `/auth/register`).
- **Core Processing Pipeline**:
  1. `POST /videos/upload` — Video ingestion
  2. `PoseEstimator` & `ShotSegmenter` — Frame extraction & phase identification
  3. `BiomechanicsEngine` — Kinematic comparison against ideal swing models
  4. `Visualizer` — On-frame rendering (cv2 shape primitives)

---

## Computer Vision & Kinematics Engine
- **Pose Extraction**: MediaPipe Pose for 33 full-body 2D keypoint landmarks per frame.
- **Shot Classification**: Automatically identifies shots (Cover Drive, Straight Drive, Pull Shot, Cut, Sweep, Stance).
- **Biomechanical Metrics Calculated**:
  - Front Knee Flexion & Collapse angle (Target ~135°)
  - Top/Bottom Elbow angles during backlift and downswing
  - Head Position relative to base of support & front knee
  - Bat Swing path trajectory & alignment

---

## Pure Visual Feedback System (No Text Overlays)
- **Visual Overlays**:
  - 🔴 **Red Highlights**: Highlight body parts out of position (e.g., knee collapse, head tilt).
  - 🟢 **Green / Ideal Path**: Ghost overlays and ideal bat trajectory lines.
  - 🎯 **Directional Arrows**: Pointing in the precise direction of required physical correction.
  - ⏱️ **Frame Markers**: Specific keyframes pinned to Stance, Backlift, Downswing, Impact, and Follow-Through.

---

## End-to-End System Data Flow
1. **Record/Upload**: Mobile app records shot video and sends multipart upload to FastAPI.
2. **Analysis Enqueued**: Backend processes raw `.mp4` through MediaPipe Pose and optical flow segmentation.
3. **Kinematic Comparison**: Angles and body alignment are measured against tolerance thresholds in `technique_models.py`.
4. **Visual Rendering**: `visualizer.py` bakes visual primitives directly into video frames.
5. **Playback**: Mobile polls status endpoint, retrieves overlay URL, and streams annotated video in real time.

---

## Live Demo & System Verification
- **Backend**: FastAPI running on `0.0.0.0:8000` (LAN accessible for physical devices).
- **Mobile**: Metro Bundler active via Expo Go.
- **Permissions**: `android.permission.RECORD_AUDIO` and `CAMERA` verified on test devices.
- **Result**: Immediate, interactive, visual-first coaching directly on recorded batting swings.
