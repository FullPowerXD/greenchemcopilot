import re


CHEMICAL_FORMULA_REGEX = re.compile(
    r'^(?:[A-Z][a-z]?\d*(?:\([^)]*\)\d*)?)+$'
)


def is_valid_formula(formula: str) -> bool:
    return bool(CHEMICAL_FORMULA_REGEX.match(formula.replace(" ", "")))
