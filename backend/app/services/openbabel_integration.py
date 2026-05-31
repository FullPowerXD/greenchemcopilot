from typing import Optional, Dict

try:
    from openbabel import openbabel
    OB_AVAILABLE = True
except ImportError:
    OB_AVAILABLE = False


class FormatConverter:
    @staticmethod
    def convert(input_data: str, from_format: str, to_format: str) -> Optional[str]:
        if not OB_AVAILABLE:
            return None
        try:
            obconv = openbabel.OBConversion()
            obconv.SetInFormat(from_format)
            obconv.SetOutFormat(to_format)
            mol = openbabel.OBMol()
            if not obconv.ReadString(mol, input_data):
                return None
            return obconv.WriteString(mol)
        except Exception:
            return None

    @staticmethod
    def smiles_to_mol(smiles: str) -> Optional[str]:
        return FormatConverter.convert(smiles, "smi", "mol")

    @staticmethod
    def smiles_to_sdf(smiles: str) -> Optional[str]:
        return FormatConverter.convert(smiles, "smi", "sdf")

    @staticmethod
    def mol_to_smiles(mol_block: str) -> Optional[str]:
        return FormatConverter.convert(mol_block, "mol", "smi")


format_converter = FormatConverter()
