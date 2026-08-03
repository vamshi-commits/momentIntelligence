# pyrefly: ignore [missing-import]
import numpy as np
# pyrefly: ignore [missing-import]
import pytest
from app.ai.angle_calculator import AngleCalculator
from app.ai.movement_analytics import MovementAnalytics
from app.ai.peak_detector import PeakMomentDetector
from app.ai.report_generator import ReportGenerator

def test_peak_moment_detector():
    mock_frames = []
    for f in range(1, 31):
        knee_angle = 170.0 - (45.0 * np.sin(f / 5.0))
        mock_frames.append({
            "frame": f,
            "timestamp_sec": f / 30.0,
            "angles": {
                "left_knee": knee_angle,
                "right_knee": knee_angle + 1.0,
                "left_elbow": 140.0,
                "right_elbow": 140.0,
                "left_hip": 160.0,
                "right_hip": 160.0,
            }
        })

    peaks = PeakMomentDetector.detect_peak_moments(mock_frames, fps=30.0)
    assert isinstance(peaks, list)
    assert len(peaks) > 0
    assert "frame" in peaks[0]
    assert "form_score" in peaks[0]
    assert "label" in peaks[0]
    assert "coaching_tip" in peaks[0]

def test_angle_calculator_90_degrees():
    # Right angle: A=(1,0,0), B=(0,0,0), C=(0,1,0)
    a = np.array([1.0, 0.0, 0.0])
    b = np.array([0.0, 0.0, 0.0])
    c = np.array([0.0, 1.0, 0.0])
    angle = AngleCalculator.calculate_angle_3d(a, b, c)
    assert abs(angle - 90.0) < 1e-5

def test_angle_calculator_180_degrees():
    # Straight line: A=(1,0,0), B=(0,0,0), C=(-1,0,0)
    a = np.array([1.0, 0.0, 0.0])
    b = np.array([0.0, 0.0, 0.0])
    c = np.array([-1.0, 0.0, 0.0])
    angle = AngleCalculator.calculate_angle_3d(a, b, c)
    assert abs(angle - 180.0) < 1e-5

def test_movement_analytics_scoring():
    # Mock time series frames
    mock_frames = []
    for f in range(1, 31):
        mock_frames.append({
            "frame": f,
            "timestamp_sec": f / 30.0,
            "angles": {
                "left_elbow": 140.0 + np.sin(f / 5.0) * 10,
                "right_elbow": 142.0 + np.sin(f / 5.0) * 10,
                "left_knee": 170.0 - (f * 1.5),
                "right_knee": 168.0 - (f * 1.5),
                "left_hip": 175.0 - (f * 0.5),
                "right_hip": 175.0 - (f * 0.5),
                "left_shoulder": 80.0,
                "right_shoulder": 82.0,
            },
            "landmarks_2d": [
                {"id": 23, "x": 0.45, "y": 0.6},
                {"id": 24, "x": 0.55, "y": 0.6},
                {"id": 11, "x": 0.44, "y": 0.3},
                {"id": 12, "x": 0.56, "y": 0.3},
            ]
        })

    metrics = MovementAnalytics.calculate_metrics(mock_frames)

    assert "stability_score" in metrics
    assert "balance_score" in metrics
    assert "symmetry_score" in metrics
    assert "mobility_score" in metrics
    assert "overall_score" in metrics

    assert 0 <= metrics["stability_score"] <= 100
    assert 0 <= metrics["balance_score"] <= 100
    assert 0 <= metrics["symmetry_score"] <= 100
    assert 0 <= metrics["mobility_score"] <= 100

def test_report_generator():
    mock_analytics = {
        "stability_score": 88.5,
        "balance_score": 91.2,
        "symmetry_score": 85.0,
        "mobility_score": 82.0,
        "overall_score": 86.8,
        "joint_statistics": {
            "left_knee": {"min": 90.0, "max": 175.0, "mean": 130.0},
            "right_knee": {"min": 92.0, "max": 174.0, "mean": 131.0}
        }
    }
    video_meta = {"video_id": "test_id", "filename": "test.mp4", "duration_sec": 5.0}
    report = ReportGenerator.generate_report(video_meta, [], mock_analytics)

    assert "summary" in report
    assert "scores" in report
    assert "observations" in report
    assert "recommendations" in report
    assert len(report["observations"]) > 0
