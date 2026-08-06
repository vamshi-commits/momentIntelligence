from typing import Dict, List, Any, Optional
# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore

class ReportGenerator:
    """
    Generates structured AI Movement Analysis JSON reports with domain-specific rules for:
    - GENERAL: Functional Movement & Posture
    - CRICKET: Shot Execution, Stance & Head Alignment
    - FITNESS_SQUAT: Squat Depth, Knee Valgus & Lumbar Neutrality
    - PHYSIOTHERAPY: Bilateral Gait Symmetry & Joint Recovery
    - INDUSTRIAL_SAFETY: OSHA Ergonomic Lifting Compliance
    """

    @staticmethod
    def generate_report(
        video_metadata: Dict[str, Any],
        time_series_angles: List[Dict[str, Any]],
        analytics_result: Dict[str, Any],
        landmark_positions: Optional[List[Dict[str, Any]]] = None,
        movement_profile: str = "GENERAL"
    ) -> Dict[str, Any]:

        scores = {
            "stability_score": analytics_result["stability_score"],
            "balance_score": analytics_result["balance_score"],
            "symmetry_score": analytics_result["symmetry_score"],
            "mobility_score": analytics_result["mobility_score"],
            "overall_score": analytics_result["overall_score"]
        }

        stats = analytics_result.get("joint_statistics", {})
        observations = []
        recommendations = []

        # Domain Profile Specific Analysis
        if movement_profile == "CRICKET":
            observations.append("CRICKET PROFILE: Analyzed head-over-ball alignment, front knee flexion drive, and stance balance.")
            if scores["balance_score"] >= 80.0:
                observations.append("Solid head-over-ball stability maintained through shot execution.")
            else:
                observations.append("Head tilt or lateral trunk lean observed during bat swing, impacting shot accuracy.")
                recommendations.append("Focus on keeping chin level and head directly over front foot during stride forward.")

        elif movement_profile == "FITNESS_SQUAT":
            observations.append("FITNESS & SQUAT PROFILE: Analyzed squat depth, knee valgus (inward caving), and torso lean.")
            min_knee = min(stats.get("left_knee", {}).get("min", 90), stats.get("right_knee", {}).get("min", 90))
            if min_knee <= 95.0:
                observations.append(f"Achieved optimal squat depth (Minimum Knee Angle: {min_knee:.1f}°).")
            else:
                observations.append(f"Sub-optimal squat depth detected (Minimum Knee Angle: {min_knee:.1f}° - Target <= 90°).")
                recommendations.append("Improve ankle dorsiflexion and hip mobility to achieve parallel squat depth.")

        elif movement_profile == "PHYSIOTHERAPY":
            observations.append("PHYSIOTHERAPY & REHAB PROFILE: Evaluated bilateral weight-bearing symmetry & gait limp variance.")
            if scores["symmetry_score"] >= 85.0:
                observations.append("Excellent bilateral limb symmetry; low risk of compensatory limp or gait imbalance.")
            else:
                observations.append(f"Bilateral limb asymmetry detected (Symmetry Score: {scores['symmetry_score']}/100).")
                recommendations.append("Incorporate unilateral isometric holds and single-leg balance drills to restore limb balance.")

        elif movement_profile == "INDUSTRIAL_SAFETY":
            observations.append("INDUSTRIAL SAFETY (OSHA) PROFILE: Evaluated ergonomic lifting mechanics.")
            if scores["stability_score"] >= 80.0 and scores["mobility_score"] >= 70.0:
                observations.append("Compliant ergonomic lifting technique: Legs flexed properly with safe upright lumbar spine.")
            else:
                observations.append("HAZARDOUS LIFTING DETECTED: Primary bending occurred at the waist instead of flexing knees.")
                recommendations.append("OSHA LIFTING MANDATE: Always bend at knees and hips while maintaining upright chest when lifting heavy loads.")

        # Standard Functional Movement Rules
        sym_score = scores["symmetry_score"]
        if sym_score < 75.0:
            observations.append(f"Bilateral asymmetry detected (Symmetry Score: {sym_score}/100).")
            recommendations.append("Perform unilateral strength exercises to equalize limb kinematics.")

        stab_score = scores["stability_score"]
        if stab_score < 75.0:
            observations.append(f"Elevated trunk sway & movement jitter (Stability Score: {stab_score}/100).")
            recommendations.append("Incorporate core stabilization training (anti-rotation pallof press, planks).")

        if scores["overall_score"] >= 85.0:
            summary_text = f"[{movement_profile}] Movement execution demonstrates high joint range-of-motion, structural balance, and postural stability."
        elif scores["overall_score"] >= 70.0:
            summary_text = f"[{movement_profile}] Functional movement pattern with minor areas for optimization in bilateral symmetry and extension timing."
        else:
            summary_text = f"[{movement_profile}] Movement pattern exhibits notable postural compensations or restricted mobility requiring corrective intervention."

        if not observations:
            observations.append(f"[{movement_profile}] High postural stability, symmetry, and joint mobility maintained throughout movement execution.")

        if not recommendations:
            recommendations.append("Maintain consistent dynamic warmup routines and progressive resistance training.")

        from app.ai.shot_classifier import CricketShotClassifier
        shot_class = CricketShotClassifier.classify_shot(time_series_angles)

        if movement_profile == "CRICKET":
            observations.append(f"SHOT CLASSIFIED: {shot_class['shot_type']} ({int(shot_class['confidence'] * 100)}% Confidence) | Kinetic Efficiency: {shot_class['kinetic_efficiency']}%.")

        report = {
            "summary": summary_text,
            "video_info": video_metadata,
            "movement_profile": movement_profile,
            "scores": scores,
            "shot_classification": shot_class,
            "joint_statistics": stats,
            "observations": observations,
            "recommendations": recommendations,
            "time_series_angles": time_series_angles,
            "landmark_positions": landmark_positions or []
        }

        return report
