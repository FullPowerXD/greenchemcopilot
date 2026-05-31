# Methodology — GreenChem Copilot

> **⚠️ IMPORTANT**: This project is a **Proof of Concept / MVP** developed in under 48h. All metrics and scores are **ILLUSTRATIVE** and should be replaced with experimentally validated data before use in decision-making.

---

## 1. Green Score

| Property | Value |
|----------|-------|
| **Formula** | `Green Score = 0.4 × Safety + 0.3 × Biodegradability + 0.3 × Environmental Impact` |
| **Where** | `scoring_engine.py:101-103` |
| **Reference** | Anastas & Warner, *12 Principles of Green Chemistry*, 1998 |
| **Status** | ✅ Weights are configurable via `scoring_weights` DB table |
| **Caveat** | Weights are illustrative; adjust per use case |

### Sub-components

- **Safety** `= 100 − Toxicity` (toxicity score 0-100)
- **Environmental Impact** `= 100 − env_impact_score` (env. impact score 0-100)
- **Biodegradability** (biodegradability score 0-100, used directly)

---

## 2. Toxicity Score

| Property | Value |
|----------|-------|
| **Scale** | 0 (non-toxic) to 100 (extremely toxic) |
| **Where** | `scoring_engine.py:5-15` (lookup table) |
| **Source** | Demo values based on GHS hazard classifications and PubChem hazard data (2024) |
| **Reference** | EPA CompTox Chemicals Dashboard: <https://comptox.epa.gov> |
| **Status** | 🔴 Static lookup table — replace with validated toxicology data |

---

## 3. Environmental Impact Score

| Property | Value |
|----------|-------|
| **Scale** | 0 (minimal) to 100 (severe) |
| **Where** | `scoring_engine.py:17-27` (lookup table) |
| **Source** | Demo values based on EPA Environmental Fate data |
| **Reference** | EPA ECOTOX Knowledgebase: <https://cfpub.epa.gov/ecotox/> |
| **Status** | 🔴 Static lookup table — replace with measured ecotoxicity data |

---

## 4. Biodegradability Score

| Property | Value |
|----------|-------|
| **Scale** | 0 (non-biodegradable) to 100 (readily biodegradable) |
| **Where** | `scoring_engine.py:29-39` (lookup table) |
| **Source** | Demo values based on OECD 301 Ready Biodegradability framework |
| **Reference** | OECD eChemPortal: <https://www.echemportal.org> |
| **Status** | 🔴 Static lookup table — replace with OECD 301/302 measured values |

---

## 5. E-Factor (Environmental Factor)

| Property | Value |
|----------|-------|
| **Formula** | `E-Factor = waste_kg / product_kg` (kg waste per kg product) |
| **Where** | `green_metrics.py:7-10` |
| **Reference** | Sheldon, R.A. (2017). *The E Factor 25 years on.* Green Chemistry, 19(1), 18-43. DOI: [10.1039/C6GC02157C](https://doi.org/10.1039/C6GC02157C) |
| **Status** | 🟡 Uses static lookup by chemical name; replace with process-specific mass balance |

### Rating thresholds

| E-Factor | Rating | Reference |
|----------|--------|-----------|
| < 2 | EXCELLENT | Sheldon (2017) |
| 2–5 | GOOD | Sheldon (2017) |
| 5–10 | MODERATE | Sheldon (2017) |
| > 10 | POOR | Sheldon (2017) |

---

## 6. Atom Economy

| Property | Value |
|----------|-------|
| **Formula** | `(MW_product / MW_reactants) × 100` (%) |
| **Where** | `green_metrics.py:13-16` |
| **Reference** | Trost, B.M. (1991). *The Atom Economy — A Search for Synthetic Efficiency.* Science, 254(5037), 1471-1477. |
| **Status** | 🔴 Currently uses hardcoded demo values (MW=100 / 120) → always returns 83.33%. Replace with reaction-specific molecular weights. |

---

## 7. Waste Score

| Property | Value |
|----------|-------|
| **Formula** | `max(0, 100 − waste_per_kg × 20)` where `waste = solvent + water + energy_kwh × 0.1` |
| **Where** | `green_metrics.py:19-32` |
| **Parameters** | Energy-to-waste factor: `0.1 kg/kWh`; penalty: `20 pts per kg/kg` |
| **Status** | 🔴 Penalty factors are illustrative — calibrate with LCA data |

---

## 8. Energy Score

| Property | Value |
|----------|-------|
| **Formula** | `max(0, 100 − (temp_penalty + time_penalty + pressure_penalty))` |
| **Where** | `green_metrics.py:35-45` |
| **Penalties** | Temperature: `(T − 25) / 3`; Time: `t × 2`; Pressure: `(P − 1) × 5` |
| **Status** | 🔴 Penalty multipliers are illustrative — calibrate with energy audit data |

---

## 9. Yield Score

| Property | Value |
|----------|-------|
| **Formula** | `(actual_yield / theoretical_yield) × 100`, capped 0–100 |
| **Where** | `green_metrics.py:48-56` |
| **Status** | 🔴 Currently uses hardcoded demo value (85% yield). Replace with experimental yields. |

---

## 10. Risk Level

| Property | Value |
|----------|-------|
| **Logic** | `toxicity ≥ 70 → "high"`, `≥ 40 → "medium"`, else `"low"` |
| **Where** | `scoring_engine.py:105-110` |
| **Status** | 🔴 Thresholds are not aligned with any specific regulatory framework. Consider aligning with GHS classification or REACH limits. |

---

## 11. DeepChem Toxicity Prediction (Stub)

| Property | Value |
|----------|-------|
| **Model** | GraphConv neural network |
| **Where** | `deepchem_integration.py:12-24` |
| **Status** | 🔴 **STUB** — always returns fixed `toxicity=65.0`, `env_hazard=55.0`, `confidence=0.72` |
| **Plan** | Train on Tox21 dataset: <https://tripod.nih.gov/tox21/> |

---

## 12. Validation Parameters (Recommendation Validator)

| Parameter | Value | Meaning |
|-----------|-------|---------|
| Alternative toxicity | `orig × 0.6` | Estimated 40% reduction |
| Alternative env. impact | `orig × 0.5` | Estimated 50% reduction |
| Alternative biodegradability | `orig × 1.3` | Estimated 30% improvement |
| Alternative green score | `min(100, orig × 1.3)` | Estimated 30% improvement |

| Property | Value |
|----------|-------|
| **Where** | `recommendation_validator.py` |
| **Status** | 🔴 All multipliers are demo estimates — replace with measured comparison data |

---

## 13. Uncertainty Engine

| Property | Value |
|----------|-------|
| **Confidence → Uncertainty mapping** | `≥ 0.8 → LOW (15%)`, `≥ 0.5 → MEDIUM (40%)`, else `HIGH (70%)` |
| **Where** | `uncertainty_engine.py` |
| **Status** | 🔴 Thresholds and percentages are illustrative |

---

## Planned Improvements (Post-MVP)

1. **Replace static lookup tables** with calls to live APIs (PubChem PUG REST, EPA CompTox)
2. **Train DeepChem model** on Tox21, ESOL, and ClinTox datasets
3. **Integrate RDKit** for experimental molecular descriptor calculation
4. **Replace demo multipliers** with data-driven estimates from literature meta-analysis
5. **Align risk thresholds** with REACH / GHS / CLP regulatory frameworks
6. **Add LCA-based weighting** for Waste and Energy scores
