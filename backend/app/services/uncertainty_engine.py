import random
from typing import Dict, List

# =====================================================================
# UNCERTAINTY THRESHOLDS
# These classify prediction confidence into LOW / MEDIUM / HIGH
# uncertainty levels. ILLUSTRATIVE thresholds for demo purposes.
# =====================================================================
HIGH_CONFIDENCE_THRESHOLD: float = 0.8
MEDIUM_CONFIDENCE_THRESHOLD: float = 0.5

# Assumed uncertainty percentages per level (DEMO values)
UNCERTAINTY_PCT_LOW: float = 15.0
UNCERTAINTY_PCT_MEDIUM: float = 40.0
UNCERTAINTY_PCT_HIGH: float = 70.0

# Number of limitations to sample per uncertainty report
LIMITATIONS_SAMPLE_COUNT: int = 3


class UncertaintyEngine:
    LIMITATIONS_DB: Dict[str, List[str]] = {
        "alternative": [
            "Limited literature available for this specific compound class",
            "Similar compound used for comparison due to data gaps",
            "Experimental validation recommended before implementation",
            "Toxicity data based on analog studies, not direct measurements",
            "Environmental fate data is extrapolated from structural analogs",
            "Biodegradation rates are estimated, not experimentally determined",
            "Industrial scalability of alternative not fully verified",
            "Economic feasibility assessment recommended alongside green chemistry evaluation",
        ],
        "environmental": [
            "Environmental impact estimates based on limited ecotoxicity data",
            "Long-term ecological effects not fully characterized",
            "Bioaccumulation potential estimated from LogP, not measured",
            "Aquatic toxicity data may not represent chronic exposure scenarios",
            "Soil and sediment impacts not evaluated in current assessment",
        ],
        "process": [
            "Energy consumption estimates are theoretical, not measured",
            "Process optimization requires experimental validation at scale",
            "Catalyst recovery efficiency assumed at 90% for estimation",
            "Solvent recycling rates are industry averages, not process-specific",
        ],
    }

    @staticmethod
    def calculate_uncertainty(confidence_score: float, recommendation_type: str = "alternative") -> dict:
        if confidence_score >= HIGH_CONFIDENCE_THRESHOLD:
            level = "LOW"
            uncertainty_pct = UNCERTAINTY_PCT_LOW
        elif confidence_score >= MEDIUM_CONFIDENCE_THRESHOLD:
            level = "MEDIUM"
            uncertainty_pct = UNCERTAINTY_PCT_MEDIUM
        else:
            level = "HIGH"
            uncertainty_pct = UNCERTAINTY_PCT_HIGH

        limitations = UncertaintyEngine.LIMITATIONS_DB.get(
            recommendation_type,
            UncertaintyEngine.LIMITATIONS_DB["alternative"],
        )

        selected = random.sample(limitations, min(LIMITATIONS_SAMPLE_COUNT, len(limitations)))

        return {
            "confidence": round(confidence_score * 100, 1),
            "uncertainty_level": level,
            "uncertainty_percentage": uncertainty_pct,
            "limitations": selected,
        }


uncertainty_engine = UncertaintyEngine()
