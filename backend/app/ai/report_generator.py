from typing import Optional
from typing import Dict, List, Any
# pyrefly: ignore [missing-import]
import numpy as np

class ReportGenerator:
    """
    Generates structured AI Movement Analysis JSON reports containing:
    - Executive Summary & Overall Score
    - Movement Metric Scores (Stability, Balance, Symmetry, Mobility)
    - Time-series Joint Angles
    - Detailed Joint Statistics
    - Biomechanical Observations
    - Actionable Recommendations
    """

    @staticmethod
    def generate_report(
        video_metadata: Dict[str, Any],
        time_series_angles: List[Dict[str, Any]],
        analytics_result: Dict[str, Any],
        landmark_positions: Optional[List[Dict[str, Any]]] = None,
        perfect_moments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:

        scores = {
            "stability_score": analytics_result["stability_score"],
            "balance_score": analytics_result["balance_score"],
            "symmetry_score": analytics_result["symmetry_score"],
            "mobility_score": analytics_result["mobility_score"],
            "overall_score": analytics_result["overall_score"]
        }

        stats = analytics_result.get("joint_statistics", {})

        # Generate observations based on biomechanical thresholds
        observations = []
        recommendations = []

        # Check Symmetry
        sym_score = scores["symmetry_score"]
        if sym_score < 75.0:
            observations.append(
                f"Significant bilateral movement asymmetry detected (Symmetry Score: {sym_score}/100). Left vs. right limb kinematic patterns deviate noticeably."
            )
            recommendations.append(
                "Perform unilateral strength and mobility exercises (e.g., single-leg squats, single-arm presses) to address limb imbalances."
            )
        else:
            observations.append(
                f"Good bilateral symmetry maintained across key joint pairs (Symmetry Score: {sym_score}/100)."
            )

        # Check Stability
        stab_score = scores["stability_score"]
        if stab_score < 75.0:
            observations.append(
                f"Elevated trunk sway and center-of-mass jitter observed (Stability Score: {stab_score}/100)."
            )
            recommendations.append(
                "Incorporate core stabilization training (e.g., anti-rotation pallof press, isometric planks) to stabilize center-of-mass."
            )
        else:
            observations.append(
                f"High postural stability and controlled center-of-mass alignment (Stability Score: {stab_score}/100)."
            )

        # Check Knee & Hip Range of Motion
        left_knee_stats = stats.get("left_knee", {})
        right_knee_stats = stats.get("right_knee", {})

        if left_knee_stats and right_knee_stats:
            lk_rom = left_knee_stats.get("max", 0) - left_knee_stats.get("min", 0)
            rk_rom = right_knee_stats.get("max", 0) - right_knee_stats.get("min", 0)

            if abs(lk_rom - rk_rom) > 15.0:
                observations.append(
                    f"Knee dynamic range of motion discrepancy: Left knee RoM is {lk_rom:.1f}° vs Right knee RoM of {rk_rom:.1f}°."
                )
                recommendations.append(
                    "Evaluate ankle dorsiflexion and hamstring elasticity on the restricted limb to equalize joint flexion capacity."
                )

        # General recommendation
        if scores["overall_score"] >= 85.0:
            summary_text = "Movement execution demonstrates excellent joint range-of-motion, structural balance, and dynamic postural stability."
        elif scores["overall_score"] >= 70.0:
            summary_text = "Solid functional movement pattern with minor areas for optimization in bilateral symmetry and joint extension timing."
        else:
            summary_text = "Movement pattern exhibits notable postural compensations, asymmetry, or restricted mobility requiring corrective intervention."

        if not recommendations:
            recommendations.append("Maintain consistent dynamic warmup routines and progressive resistance training to preserve ideal kinematics.")

        report = {
            "summary": summary_text,
            "video_info": video_metadata,
            "scores": scores,
            "joint_statistics": stats,
            "observations": observations,
            "recommendations": recommendations,
            "time_series_angles": time_series_angles,
            "landmark_positions": landmark_positions or [],
            "perfect_moments": perfect_moments or []
        }

        return report
