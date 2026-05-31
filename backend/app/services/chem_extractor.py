import re
import httpx
import asyncio
from typing import List, Dict, Optional

# =====================================================================
# COMMON CHEMICAL DATABASE
# Source: Demo dataset compiled from PubChem (https://pubchem.ncbi.nlm.nih.gov/)
#         and common laboratory chemicals. ILLUSTRATIVE — in production,
#         load from a validated chemical database or API.
# Fields: name, formula, CAS, SMILES, molecular_weight, log_p
# =====================================================================
COMMON_CHEMICALS = [
    {"name": "Ethanol", "formula": "C2H5OH", "cas": "64-17-5", "smiles": "CCO", "molecular_weight": 46.07, "log_p": -0.31},
    {"name": "Methanol", "formula": "CH3OH", "cas": "67-56-1", "smiles": "CO", "molecular_weight": 32.04, "log_p": -0.74},
    {"name": "Acetone", "formula": "C3H6O", "cas": "67-64-1", "smiles": "CC(=O)C", "molecular_weight": 58.08, "log_p": -0.24},
    {"name": "Toluene", "formula": "C7H8", "cas": "108-88-3", "smiles": "CC1=CC=CC=C1", "molecular_weight": 92.14, "log_p": 2.73},
    {"name": "Benzene", "formula": "C6H6", "cas": "71-43-2", "smiles": "C1=CC=CC=C1", "molecular_weight": 78.11, "log_p": 2.13},
    {"name": "Chloroform", "formula": "CHCl3", "cas": "67-66-3", "smiles": "C(Cl)(Cl)Cl", "molecular_weight": 119.38, "log_p": 1.97},
    {"name": "Acetic Acid", "formula": "CH3COOH", "cas": "64-19-7", "smiles": "CC(=O)O", "molecular_weight": 60.05, "log_p": -0.17},
    {"name": "Sulfuric Acid", "formula": "H2SO4", "cas": "7664-93-9", "smiles": "OS(=O)(=O)O", "molecular_weight": 98.08, "log_p": -2.20},
    {"name": "Hydrochloric Acid", "formula": "HCl", "cas": "7647-01-0", "smiles": "Cl", "molecular_weight": 36.46, "log_p": 0.25},
    {"name": "Sodium Hydroxide", "formula": "NaOH", "cas": "1310-73-2", "smiles": "[OH-].[Na+]", "molecular_weight": 40.00, "log_p": -0.77},
    {"name": "Dichloromethane", "formula": "CH2Cl2", "cas": "75-09-2", "smiles": "C(Cl)Cl", "molecular_weight": 84.93, "log_p": 1.25},
    {"name": "Diethyl Ether", "formula": "C4H10O", "cas": "60-29-7", "smiles": "CCOCC", "molecular_weight": 74.12, "log_p": 0.89},
    {"name": "Hexane", "formula": "C6H14", "cas": "110-54-3", "smiles": "CCCCCC", "molecular_weight": 86.18, "log_p": 3.90},
    {"name": "Cyclohexane", "formula": "C6H12", "cas": "110-82-7", "smiles": "C1CCCCC1", "molecular_weight": 84.16, "log_p": 3.44},
    {"name": "Pyridine", "formula": "C5H5N", "cas": "110-86-1", "smiles": "C1=CC=NC=C1", "molecular_weight": 79.10, "log_p": 0.73},
    {"name": "Phenol", "formula": "C6H5OH", "cas": "108-95-2", "smiles": "C1=CC=C(C=C1)O", "molecular_weight": 94.11, "log_p": 1.46},
    {"name": "Formaldehyde", "formula": "CH2O", "cas": "50-00-0", "smiles": "C=O", "molecular_weight": 30.03, "log_p": 0.35},
    {"name": "Isopropanol", "formula": "C3H8O", "cas": "67-63-0", "smiles": "CC(C)O", "molecular_weight": 60.10, "log_p": 0.05},
    {"name": "Dimethyl Sulfoxide", "formula": "C2H6OS", "cas": "67-68-5", "smiles": "CS(=O)C", "molecular_weight": 78.13, "log_p": -1.35},
    {"name": "Tetrahydrofuran", "formula": "C4H8O", "cas": "109-99-9", "smiles": "C1CCOC1", "molecular_weight": 72.11, "log_p": 0.46},
    {"name": "Carbon Tetrachloride", "formula": "CCl4", "cas": "56-23-5", "smiles": "C(Cl)(Cl)(Cl)Cl", "molecular_weight": 153.82, "log_p": 2.83},
    {"name": "Ethyl Acetate", "formula": "C4H8O2", "cas": "141-78-6", "smiles": "CC(=O)OCC", "molecular_weight": 88.11, "log_p": 0.73},
    {"name": "Acetonitrile", "formula": "CH3CN", "cas": "75-05-8", "smiles": "CC#N", "molecular_weight": 41.05, "log_p": -0.34},
    {"name": "Water", "formula": "H2O", "cas": "7732-18-5", "smiles": "O", "molecular_weight": 18.02, "log_p": -1.38},
    {"name": "Ammonia", "formula": "NH3", "cas": "7664-41-7", "smiles": "N", "molecular_weight": 17.03, "log_p": -2.66},
    {"name": "1,4-Dioxane", "formula": "C4H8O2", "cas": "123-91-1", "smiles": "C1COCCO1", "molecular_weight": 88.11, "log_p": -0.27},
    {"name": "Nitric Acid", "formula": "HNO3", "cas": "7697-37-2", "smiles": "[N+](=O)(O)[O-]", "molecular_weight": 63.01, "log_p": -0.21},
    {"name": "Hydrogen Peroxide", "formula": "H2O2", "cas": "7722-84-1", "smiles": "OO", "molecular_weight": 34.01, "log_p": -1.31},
    {"name": "Sodium Chloride", "formula": "NaCl", "cas": "7647-14-5", "smiles": "[Na+].[Cl-]", "molecular_weight": 58.44, "log_p": -0.72},
    {"name": "Potassium Permanganate", "formula": "KMnO4", "cas": "7722-64-7", "smiles": "[O-][Mn](=O)(=O)=O.[K+]", "molecular_weight": 158.03, "log_p": -1.50},
]


CHEMICAL_PATTERNS = [
    r'\b(?:[A-Z][a-z]?\d*)+\b',
    r'\b[A-Z][a-z]?\([^)]*\)\d*\b',
]


class ChemicalExtractor:
    @staticmethod
    def extract(text: str) -> List[Dict]:
        found = []
        seen = set()

        for chem in COMMON_CHEMICALS:
            name = chem["name"]
            name_lower = name.lower()
            if not re.search(rf'\b{re.escape(name_lower)}\b', text, re.IGNORECASE) or name in seen:
                continue
            conc_val = None
            sep_match = re.search(
                rf'{re.escape(chem["name"])}[^-:\n]*[-:]\s*(\d+(?:\.\d+)?)\s*(?:mL?|g|mg|drops?|M|mol|%)',
                text, re.IGNORECASE
            )
            if sep_match:
                conc_val = sep_match.group(1)
            concentration = f"{conc_val} M/L" if conc_val else None
            seen.add(name)
            found.append({
                **chem,
                "concentration": concentration,
            })

        return found

    @staticmethod
    async def validate_with_pubchem(chemicals: List[Dict]) -> List[Dict]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            for chem in chemicals:
                cas = chem.get("cas")
                if cas:
                    try:
                        resp = await client.get(
                            f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{cas}/cids/JSON"
                        )
                        if resp.status_code == 200:
                            data = resp.json()
                            cids = data.get("IdentifierList", {}).get("CID", [])
                            if cids:
                                chem["pubchem_cid"] = cids[0]
                    except Exception:
                        pass
        return chemicals
