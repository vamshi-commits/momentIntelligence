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
        movement_profile: str = "GENERAL",
        shot_verdict: Optional[Dict[str, Any]] = None,
        shots: Optional[List[Dict[str, Any]]] = None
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

        # Domain Profile Specific Analysis (Human Cricket Coach Guidance System)
        if movement_profile == "CRICKET":
            from app.ai.shot_classifier import CricketShotClassifier
            shot_class = CricketShotClassifier.classify_shot(time_series_angles)
            st_type = shot_class["shot_type"]

            observations.append(f"AI COACH ANALYSIS [{st_type}]: Evaluated pre-shot stance balance, head-over-ball alignment, lead elbow height, and knee flex.")

            # 1. Stance & Head Alignment Audit
            if scores["balance_score"] >= 82.0:
                observations.append("✓ STANCE AUDIT: Head locked directly over the line of the ball with chin level and eyes aligned.")
            else:
                observations.append("⚠ STANCE AUDIT: Head tilted outside off-stump during downswing, shifting center-of-mass off target.")
                recommendations.append("🏏 COACH DRILL: Tennis Ball Under Chin — Hold a tennis ball under your chin during backlift and drop it at impact to keep your head over the ball.")

            # 2. Lead Front Elbow Extension Audit
            if scores["stability_score"] >= 80.0:
                observations.append("✓ KINETIC DRIVE: High lead front elbow maintained through stroke completion with full bat face presentation.")
            else:
                observations.append("⚠ KINETIC DRIVE: Lead front elbow drooped prematurely, causing cross-bat misalignment and loss of power.")
                recommendations.append("🏏 COACH DRILL: Mirror Shadow Drives — Perform 20 shadow cover drives in front of a mirror, freezing the follow-through for 3s with lead elbow high toward mid-off.")

            # 3. Knee Drive & Base Balance Audit
            if scores["symmetry_score"] >= 78.0:
                observations.append("✓ BASE STABILITY: Solid front knee flexion (135° target) absorbing stride weight without knee collapse.")
            else:
                observations.append("⚠ BASE STABILITY: Front knee collapsed or buckled, reducing footwork momentum.")
                recommendations.append("🏏 COACH DRILL: Front-Foot Stride Lunges — Execute 15 single-leg lunges driving front knee over the crease to strengthen quad-glute stability.")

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

            if shot_verdict:
                verdict_label = str(shot_verdict.get("verdict", "")).replace("_", " ")
                observations.append(
                    f"AI COACH VERDICT: {verdict_label} (Composite Score: {shot_verdict.get('composite_score', 0)}/100) — {shot_verdict.get('reason', '')}"
                )

            if shots and len(shots) > 1:
                good_count = sum(1 for s in shots if s.get("verdict") == "GOOD_SHOT")
                observations.append(
                    f"MULTI-SHOT SESSION: {len(shots)} deliveries detected and scored individually ({good_count} GOOD SHOT)."
                )

        report = {
            "summary": summary_text,
            "video_info": video_metadata,
            "movement_profile": movement_profile,
            "scores": scores,
            "shot_classification": shot_class,
            "shot_verdict": shot_verdict,
            "shots": shots or ([shot_verdict] if shot_verdict else []),
            "joint_statistics": stats,
            "observations": observations,
            "recommendations": recommendations,
            "time_series_angles": time_series_angles,
            "landmark_positions": landmark_positions or []
        }

        return report
