from typing import Dict
import math

# =====================================================================
# E-FACTOR LOOKUP (kg waste / kg product)
# Source: Demo values based on typical solvent-intensive processes.
# Reference: Sheldon, R.A. (2017). "The E Factor 25 years on."
#           Green Chemistry, 19(1), 18-43. DOI: 10.1039/C6GC02157C
# ILLUSTRATIVE — replace with process-specific measured values.
# =====================================================================
E_FACTOR_LOOKUP: Dict[str, float] = {
    "Ethanol": 1.5, "Methanol": 2.0, "Water": 0.1, "Acetone": 3.5,
    "Benzene": 8.0, "Toluene": 6.0, "Hexane": 7.0, "Ethyl Acetate": 2.5,
    "Isopropanol": 2.0, "Acetonitrile": 5.0, "Dichloromethane": 10.0,
    "Diethyl Ether": 4.0, "Tetrahydrofuran": 5.5,
}
E_FACTOR_DEFAULT: float = 5.0

# E-FACTOR RATING THRESHOLDS
# Reference: Sheldon (2017) — EXCELLENT: <2, GOOD: 2-5,
#            MODERATE: 5-10, POOR: >10. (ILLUSTRATIVE thresholds)
E_FACTOR_EXCELLENT_MAX: float = 2.0
E_FACTOR_GOOD_MAX: float = 5.0
E_FACTOR_MODERATE_MAX: float = 10.0

# =====================================================================
# WASTE SCORE PARAMETERS
# These are DEMO conversion factors — use process-specific data.
# =====================================================================
ENERGY_TO_WASTE_FACTOR: float = 0.1      # kWh → kg waste equivalent
WASTE_PER_KG_PENALTY: float = 20.0       # penalty multiplier per kg waste

# =====================================================================
# ENERGY SCORE PARAMETERS
# Temperature baseline: 25°C (room temperature reference).
# Pressure baseline: 1 atm (atmospheric reference).
# Penalty factors are DEMO values for illustration.
# =====================================================================
TEMP_BASELINE_C: float = 25.0
TEMP_PENALTY_DIVISOR: float = 3.0        # °C penalty divisor
TIME_PENALTY_MULTIPLIER: float = 2.0      # hours penalty multiplier
PRESSURE_BASELINE_ATM: float = 1.0
PRESSURE_PENALTY_MULTIPLIER: float = 5.0  # atm penalty multiplier

# =====================================================================
# PROCESS SIMULATION PARAMETERS (for calculate_all_metrics)
# When real process data is unavailable, these demo factors estimate
# solvent/water/energy from the base E-factor. ILLUSTRATIVE only.
# =====================================================================
SOLVENT_FRACTION_OF_E: float = 0.5
WATER_FRACTION_OF_E: float = 0.3
ENERGY_MULTIPLIER_OF_E: float = 2.0
TEMP_OFFSET_PER_E: float = 8.0
TIME_OFFSET_PER_E: float = 0.3
DEMO_YIELD_FRACTION: float = 0.85        # assumed 85% yield for demo
ATOM_ECONOMY_NUMERATOR: float = 100.0    # demo MW_product
ATOM_ECONOMY_DENOMINATOR: float = 120.0  # demo MW_reactants

# =====================================================================
# YIELD SCORE PARAMETERS
# =====================================================================
YIELD_FAILSAFE: float = 50.0


class GreenMetrics:
    @staticmethod
    def calculate_e_factor(waste_kg: float = 1.0, product_kg: float = 1.0) -> float:
        if product_kg <= 0:
            return 999.0
        return round(waste_kg / product_kg, 2)

    @staticmethod
    def calculate_atom_economy(molecular_weight_product: float, molecular_weight_reactants: float) -> float:
        if molecular_weight_reactants <= 0:
            return 0.0
        return round((molecular_weight_product / molecular_weight_reactants) * 100, 2)

    @staticmethod
    def calculate_waste_score(
        solvent_used: float = 0.0,
        water_used: float = 0.0,
        energy_kwh: float = 0.0,
        product_kg: float = 1.0,
    ) -> float:
        base_waste = solvent_used + water_used
        energy_equivalent = energy_kwh * ENERGY_TO_WASTE_FACTOR
        total_waste = base_waste + energy_equivalent
        if product_kg <= 0:
            return 100.0
        waste_per_kg = total_waste / product_kg
        score = max(0, min(100, 100 - (waste_per_kg * WASTE_PER_KG_PENALTY)))
        return round(score, 2)

    @staticmethod
    def calculate_energy_score(
        temperature_c: float = 25.0,
        reaction_time_h: float = 1.0,
        pressure_atm: float = 1.0,
    ) -> float:
        temp_penalty = max(0, (temperature_c - TEMP_BASELINE_C) / TEMP_PENALTY_DIVISOR)
        time_penalty = reaction_time_h * TIME_PENALTY_MULTIPLIER
        pressure_penalty = max(0, (pressure_atm - PRESSURE_BASELINE_ATM) * PRESSURE_PENALTY_MULTIPLIER)
        total_penalty = temp_penalty + time_penalty + pressure_penalty
        score = max(0, min(100, 100 - total_penalty))
        return round(score, 2)

    @staticmethod
    def calculate_yield_score(
        actual_yield_kg: float = 0.0,
        theoretical_yield_kg: float = 1.0,
    ) -> float:
        if theoretical_yield_kg <= 0:
            return YIELD_FAILSAFE
        pct = (actual_yield_kg / theoretical_yield_kg) * 100
        pct = min(100, max(0, pct))
        return round(pct, 2)

    @staticmethod
    def calculate_all_metrics(chemical_name: str) -> Dict:
        """Calculate all green metrics using demo-estimated process params.

        NOTE: When no real process data is available, parameters are derived
        from the base E-factor lookup. This produces INTERNALLY CONSISTENT
        but NOT INDEPENDENTLY VALIDATED metrics. All values should be
        replaced with experimentally measured process data.
        """
        base_e_factor = E_FACTOR_LOOKUP.get(chemical_name, E_FACTOR_DEFAULT)

        if base_e_factor < E_FACTOR_EXCELLENT_MAX:
            e_factor_rating = "EXCELLENT"
        elif base_e_factor < E_FACTOR_GOOD_MAX:
            e_factor_rating = "GOOD"
        elif base_e_factor < E_FACTOR_MODERATE_MAX:
            e_factor_rating = "MODERATE"
        else:
            e_factor_rating = "POOR"

        return {
            "e_factor": base_e_factor,
            "e_factor_rating": e_factor_rating,
            "atom_economy": GreenMetrics.calculate_atom_economy(
                ATOM_ECONOMY_NUMERATOR, ATOM_ECONOMY_DENOMINATOR
            ),
            "waste_score": GreenMetrics.calculate_waste_score(
                solvent_used=max(0, base_e_factor * SOLVENT_FRACTION_OF_E),
                water_used=max(0, base_e_factor * WATER_FRACTION_OF_E),
                energy_kwh=base_e_factor * ENERGY_MULTIPLIER_OF_E,
                product_kg=1.0,
            ),
            "energy_score": GreenMetrics.calculate_energy_score(
                temperature_c=TEMP_BASELINE_C + (base_e_factor * TEMP_OFFSET_PER_E),
                reaction_time_h=1 + (base_e_factor * TIME_OFFSET_PER_E),
                pressure_atm=PRESSURE_BASELINE_ATM,
            ),
            "yield_score": GreenMetrics.calculate_yield_score(
                actual_yield_kg=DEMO_YIELD_FRACTION,
                theoretical_yield_kg=1.0,
            ),
        }


green_metrics = GreenMetrics()
