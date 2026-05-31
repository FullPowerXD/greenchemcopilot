from typing import Dict, List, Optional
from sqlalchemy.orm import Session

# =====================================================================
# TOXICITY SCORES (0-100 scale, 0 = non-toxic, 100 = extremely toxic)
# Source: Demo values based on GHS hazard classifications and
#         PubChem hazard data (accessed 2024). These are ILLUSTRATIVE
#         and should be replaced with validated toxicology data.
# Reference: EPA CompTox Chemicals Dashboard (https://comptox.epa.gov)
# =====================================================================
TOXICITY_LOOKUP: Dict[str, float] = {
    "Ethanol": 15, "Methanol": 60, "Acetone": 30, "Toluene": 70,
    "Benzene": 90, "Chloroform": 80, "Acetic Acid": 25, "Sulfuric Acid": 75,
    "Hydrochloric Acid": 70, "Sodium Hydroxide": 65, "Dichloromethane": 75,
    "Diethyl Ether": 50, "Hexane": 40, "Cyclohexane": 45, "Pyridine": 80,
    "Phenol": 85, "Formaldehyde": 90, "Isopropanol": 20,
    "Dimethyl Sulfoxide": 30, "Tetrahydrofuran": 60, "Carbon Tetrachloride": 90,
    "Ethyl Acetate": 25, "Acetonitrile": 70, "Water": 0, "Ammonia": 60,
    "1,4-Dioxane": 85, "Nitric Acid": 80, "Hydrogen Peroxide": 50,
    "Sodium Chloride": 5, "Potassium Permanganate": 60,
}
TOXICITY_DEFAULT: float = 50.0

# =====================================================================
# ENVIRONMENTAL IMPACT SCORES (0-100 scale, 0 = minimal, 100 = severe)
# Source: Demo values based on EPA Environmental Fate data and
#         OECD SIDS Initial Assessment Reports. ILLUSTRATIVE only.
# Reference: EPA ECOTOX Knowledgebase (https://cfpub.epa.gov/ecotox/)
# =====================================================================
ENV_IMPACT_LOOKUP: Dict[str, float] = {
    "Ethanol": 20, "Methanol": 30, "Acetone": 35, "Toluene": 75,
    "Benzene": 85, "Chloroform": 85, "Acetic Acid": 25, "Sulfuric Acid": 80,
    "Hydrochloric Acid": 75, "Sodium Hydroxide": 60, "Dichloromethane": 80,
    "Diethyl Ether": 55, "Hexane": 60, "Cyclohexane": 60, "Pyridine": 75,
    "Phenol": 85, "Formaldehyde": 85, "Isopropanol": 25,
    "Dimethyl Sulfoxide": 40, "Tetrahydrofuran": 65, "Carbon Tetrachloride": 90,
    "Ethyl Acetate": 30, "Acetonitrile": 65, "Water": 0, "Ammonia": 60,
    "1,4-Dioxane": 80, "Nitric Acid": 75, "Hydrogen Peroxide": 45,
    "Sodium Chloride": 10, "Potassium Permanganate": 55,
}
ENV_IMPACT_DEFAULT: float = 50.0

# =====================================================================
# BIODEGRADABILITY SCORES (0-100 scale, 0 = non-biodegradable, 100 = readily)
# Source: Demo values based on OECD 301 Ready Biodegradability data.
#         ILLUSTRATIVE — replace with measured OECD 301/302 values.
# Reference: OECD eChemPortal (https://www.echemportal.org)
# =====================================================================
BIODEGRADABILITY_LOOKUP: Dict[str, float] = {
    "Ethanol": 90, "Methanol": 85, "Acetone": 80, "Toluene": 30,
    "Benzene": 15, "Chloroform": 10, "Acetic Acid": 90, "Sulfuric Acid": 5,
    "Hydrochloric Acid": 5, "Sodium Hydroxide": 10, "Dichloromethane": 10,
    "Diethyl Ether": 40, "Hexane": 30, "Cyclohexane": 25, "Pyridine": 20,
    "Phenol": 20, "Formaldehyde": 30, "Isopropanol": 85,
    "Dimethyl Sulfoxide": 60, "Tetrahydrofuran": 35, "Carbon Tetrachloride": 5,
    "Ethyl Acetate": 85, "Acetonitrile": 30, "Water": 100, "Ammonia": 40,
    "1,4-Dioxane": 10, "Nitric Acid": 5, "Hydrogen Peroxide": 50,
    "Sodium Chloride": 95, "Potassium Permanganate": 20,
}
BIODEGRADABILITY_DEFAULT: float = 50.0

# =====================================================================
# DEFAULT WEIGHTS for Green Score aggregation
# Rationale (reference: Anastas & Warner, "12 Principles of Green
# Chemistry", 1998): Safety weighted highest as human health protection
# is the primary goal of green chemistry.
# These weights are configurable via the scoring_weights DB table.
# =====================================================================
DEFAULT_SAFETY_WEIGHT: float = 0.4
DEFAULT_BIODEGRADABILITY_WEIGHT: float = 0.3
DEFAULT_ENVIRONMENTAL_WEIGHT: float = 0.3

# =====================================================================
# RISK LEVEL THRESHOLDS
# These are DEMO thresholds and not derived from a specific regulatory
# framework. For production use, align with GHS classification categories
# or REACH regulatory thresholds.
# =====================================================================
RISK_HIGH_THRESHOLD: float = 70.0
RISK_MEDIUM_THRESHOLD: float = 40.0

# =====================================================================
# GREEN ALTERNATIVES
# Source: Compiled from ACS Green Chemistry Institute Solvent Selection
#         Guide, Pfizer Solvent Selection Guide, and GSK Solvent
#         Sustainability Guide. ILLUSTRATIVE — each alternative should
#         be validated on a case-by-case basis.
# =====================================================================
GREEN_ALTERNATIVES: Dict[str, Dict[str, str]] = {
    "Benzene": {"alternative": "Cyclohexane", "reason": "Cyclohexane has lower toxicity and is less carcinogenic"},
    "Toluene": {"alternative": "Methylcyclohexane", "reason": "Lower toxicity profile and better biodegradability"},
    "Dichloromethane": {"alternative": "Ethyl Acetate", "reason": "Ethyl acetate is biodegradable and has lower toxicity"},
    "Chloroform": {"alternative": "Dimethyl Carbonate", "reason": "Dimethyl carbonate is an environmentally benign solvent"},
    "Hexane": {"alternative": "Cyclohexane", "reason": "Cyclohexane has lower neurotoxicity potential"},
    "Carbon Tetrachloride": {"alternative": "Supercritical CO2", "reason": "Supercritical CO2 is non-toxic and environmentally benign"},
    "Formaldehyde": {"alternative": "Glutaraldehyde (low conc.)", "reason": "Glutaraldehyde is more biodegradable at low concentrations"},
    "Pyridine": {"alternative": "N-Methylpyrrolidone", "reason": "NMP has lower acute toxicity and is more biodegradable"},
    "Methanol": {"alternative": "Ethanol", "reason": "Ethanol is less toxic and derived from renewable sources"},
    "Acetonitrile": {"alternative": "Ethanol/Water mixtures", "reason": "Ethanol-water mixtures are greener and less toxic"},
    "Sulfuric Acid": {"alternative": "Solid Acid Catalysts", "reason": "Solid acid catalysts are recyclable and reduce waste"},
    "Hydrochloric Acid": {"alternative": "Oxalic Acid", "reason": "Oxalic acid is a safer organic acid alternative"},
    "1,4-Dioxane": {"alternative": "2-MethylTHF", "reason": "2-MethylTHF is derived from renewable sources and less toxic"},
    "Phenol": {"alternative": "Supercritical CO2 extraction", "reason": "Avoids phenol use entirely with greener extraction"},
    "Tetrahydrofuran": {"alternative": "Cyclopentyl Methyl Ether", "reason": "CPME has higher stability and lower peroxidation risk"},
}


class ScoringEngine:
    @staticmethod
    def get_weights(db: Optional[Session] = None) -> Dict[str, float]:
        if db:
            from app.models import ScoringWeights
            active = db.query(ScoringWeights).filter(ScoringWeights.is_active == True).first()
            if active:
                return {
                    "safety": active.safety_weight,
                    "biodegradability": active.biodegradability_weight,
                    "environmental": active.environmental_weight,
                    "safety_weight": active.safety_weight,
                    "biodegradability_weight": active.biodegradability_weight,
                    "environmental_weight": active.environmental_weight,
                }
        return {
            "safety": DEFAULT_SAFETY_WEIGHT,
            "biodegradability": DEFAULT_BIODEGRADABILITY_WEIGHT,
            "environmental": DEFAULT_ENVIRONMENTAL_WEIGHT,
            "safety_weight": DEFAULT_SAFETY_WEIGHT,
            "biodegradability_weight": DEFAULT_BIODEGRADABILITY_WEIGHT,
            "environmental_weight": DEFAULT_ENVIRONMENTAL_WEIGHT,
        }

    @staticmethod
    def calculate_scores(chemical_name: str, weights: Optional[Dict[str, float]] = None) -> Dict:
        toxicity = TOXICITY_LOOKUP.get(chemical_name, TOXICITY_DEFAULT)
        env_impact = ENV_IMPACT_LOOKUP.get(chemical_name, ENV_IMPACT_DEFAULT)
        biodegradability = BIODEGRADABILITY_LOOKUP.get(chemical_name, BIODEGRADABILITY_DEFAULT)

        safety_score = 100.0 - toxicity
        bio_score = biodegradability
        env_score = 100.0 - env_impact

        if weights:
            w_safety = weights.get("safety", DEFAULT_SAFETY_WEIGHT)
            w_bio = weights.get("biodegradability", DEFAULT_BIODEGRADABILITY_WEIGHT)
            w_env = weights.get("environmental", DEFAULT_ENVIRONMENTAL_WEIGHT)
        else:
            w_safety, w_bio, w_env = DEFAULT_SAFETY_WEIGHT, DEFAULT_BIODEGRADABILITY_WEIGHT, DEFAULT_ENVIRONMENTAL_WEIGHT

        green_score = round(
            w_safety * safety_score + w_bio * bio_score + w_env * env_score, 2
        )

        if toxicity >= RISK_HIGH_THRESHOLD:
            risk_level = "high"
        elif toxicity >= RISK_MEDIUM_THRESHOLD:
            risk_level = "medium"
        else:
            risk_level = "low"

        return {
            "toxicity_score": round(toxicity, 2),
            "environmental_score": round(env_impact, 2),
            "biodegradability_score": round(biodegradability, 2),
            "green_score": green_score,
            "risk_level": risk_level,
            "weights_used": {
                "safety": w_safety,
                "biodegradability": w_bio,
                "environmental": w_env,
            },
            "safety_score": round(safety_score, 2),
        }

    @staticmethod
    def get_alternative(chemical_name: str) -> Dict | None:
        result = GREEN_ALTERNATIVES.get(chemical_name)
        if result:
            return {
                "original": chemical_name,
                "alternative": result["alternative"],
                "reason": result["reason"],
            }
        return None
