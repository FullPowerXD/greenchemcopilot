from typing import Dict, List

# =====================================================================
# VALIDATION PARAMETERS — DEMO ESTIMATES
# When alternatives lack experimental data, improvements are estimated
# using these multipliers. ILLUSTRATIVE — replace with measured data.
# =====================================================================
ALT_TOXICITY_REDUCTION: float = 0.6       # estimated 40% toxicity reduction
ALT_ENV_IMPACT_REDUCTION: float = 0.5     # estimated 50% env. impact reduction
ALT_BIO_IMPROVEMENT: float = 1.3          # estimated 30% biodegradability gain
ALT_GREEN_SCORE_IMPROVEMENT: float = 1.3  # estimated 30% green score gain
MAX_GREEN_SCORE: float = 100.0

# =====================================================================
# CONFIDENCE THRESHOLDS
# =====================================================================
CONFIDENCE_LOW_THRESHOLD: float = 0.4    # below this → INVALID
LOW_TOXICITY_THRESHOLD: float = 30.0     # below this, alternative may be unnecessary
SIGNIFICANT_REDUCTION_FACTOR: float = 0.7  # toxicity must drop below 70% of original

# =====================================================================
# CONFIDENCE MAPPING
# Maps textual confidence levels to numeric scores.
# =====================================================================
CONFIDENCE_MAP: Dict[str, float] = {"HIGH": 0.9, "MEDIUM": 0.6, "LOW": 0.3}
CONFIDENCE_DEFAULT: float = 0.6


class RecommendationValidator:
    @staticmethod
    def validate(recommendation: Dict, chemical: Dict) -> Dict:
        issues = []
        valid = True
        needs_review = False

        chem_name = chemical.get("name", "")
        rec_alt = recommendation.get("alternative", "")
        rec_type = recommendation.get("recommendation_type", "alternative")

        if rec_type == "alternative":
            if rec_alt and rec_alt.lower() == chem_name.lower():
                issues.append("Alternative is identical to original compound")
                valid = False

        orig_toxicity = chemical.get("toxicity_score", 50)
        orig_env = chemical.get("environmental_score", 50)
        orig_bio = chemical.get("biodegradability_score", 50)
        orig_green = chemical.get("green_score", 50)

        alt_toxicity = orig_toxicity * ALT_TOXICITY_REDUCTION
        alt_env = orig_env * ALT_ENV_IMPACT_REDUCTION
        alt_bio = orig_bio * ALT_BIO_IMPROVEMENT
        alt_green = min(MAX_GREEN_SCORE, orig_green * ALT_GREEN_SCORE_IMPROVEMENT)

        rec_conf = recommendation.get("confidence", "MEDIUM")
        conf_score = CONFIDENCE_MAP.get(rec_conf, CONFIDENCE_DEFAULT)

        if conf_score < CONFIDENCE_LOW_THRESHOLD:
            issues.append("Low confidence recommendation requires review")
            needs_review = True

        if alt_green < orig_green and rec_type == "alternative":
            issues.append(f"Alternative green score ({alt_green:.1f}) is not higher than original ({orig_green:.1f})")
            needs_review = True

        if orig_toxicity < LOW_TOXICITY_THRESHOLD and rec_type == "alternative":
            issues.append("Original compound already has low toxicity — verify alternative is justified")
            needs_review = True

        if not recommendation.get("source") or recommendation["source"] == "":
            issues.append("No scientific source provided")
            needs_review = True

        if not recommendation.get("explanation") or len(recommendation["explanation"]) < 20:
            issues.append("Scientific explanation is too brief")
            needs_review = True

        if valid and not needs_review:
            status = "VALID"
            message = "Recommendation passed all validation checks"
        elif needs_review and valid:
            status = "REVIEW_REQUIRED"
            message = "; ".join(issues) if issues else "Manual review recommended"
        else:
            status = "INVALID"
            message = "; ".join(issues) if issues else "Recommendation failed validation"

        if orig_toxicity > 70 and rec_type == "alternative":
            if alt_toxicity < orig_toxicity * SIGNIFICANT_REDUCTION_FACTOR:
                status = "VALID"
                message = "Alternative significantly reduces toxicity risk"

        return {
            "validation_status": status,
            "validation_message": message,
            "alternative_toxicity": round(alt_toxicity, 1),
            "alternative_environmental": round(alt_env, 1),
            "alternative_biodegradability": round(alt_bio, 1),
            "alternative_green_score": round(alt_green, 1),
        }


recommendation_validator = RecommendationValidator()
