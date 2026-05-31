from typing import Optional, Dict

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, Lipinski, QED
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False


class MolecularDescriptors:
    @staticmethod
    def calculate(smiles: str) -> Optional[Dict]:
        if not RDKIT_AVAILABLE or not smiles:
            return None
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            return {
                "molecular_weight": round(Descriptors.MolWt(mol), 3),
                "log_p": round(Descriptors.MolLogP(mol), 3),
                "h_bond_donors": Lipinski.NumHDonors(mol),
                "h_bond_acceptors": Lipinski.NumHAcceptors(mol),
                "rotatable_bonds": Lipinski.NumRotatableBonds(mol),
                "tpsa": round(Descriptors.TPSA(mol), 2),
                "heavy_atom_count": mol.GetNumHeavyAtoms(),
                "ring_count": Lipinski.RingCount(mol),
            }
        except Exception:
            return None

    @staticmethod
    def smiles_from_name(chemical_name: str) -> Optional[str]:
        from app.services.chem_extractor import COMMON_CHEMICALS
        for c in COMMON_CHEMICALS:
            if c["name"].lower() == chemical_name.lower():
                return c.get("smiles")
        return None


molecular_descriptors = MolecularDescriptors()
