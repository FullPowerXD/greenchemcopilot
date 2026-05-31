"""Generate sample PDFs for testing GreenChem Copilot."""
from fpdf import FPDF
from pathlib import Path

SAMPLES_DIR = Path("sample_pdfs")
SAMPLES_DIR.mkdir(exist_ok=True)

EXPERIMENTS = [
    {
        "title": "Synthesis of Aspirin via Acetylation of Salicylic Acid",
        "content": """EXPERIMENT: Synthesis of Aspirin
DATE: 2024-03-15
CHEMICALS USED:
- Salicylic Acid (C7H6O3) - 2.0g, CAS: 69-72-7
- Acetic Anhydride (C4H6O3) - 5.0mL, CAS: 108-24-7
- Sulfuric Acid (H2SO4) - 3 drops, CAS: 7664-93-9
- Ethanol (C2H5OH) - 10mL, CAS: 64-17-5
- Distilled Water (H2O) - 50mL

PROCEDURE:
1. Dissolve 2.0g salicylic acid in 5.0mL acetic anhydride
2. Add 3 drops concentrated sulfuric acid as catalyst
3. Heat mixture at 50-60°C for 20 minutes
4. Cool in ice bath and add 50mL cold water
5. Filter precipitated aspirin crystals
6. Recrystallize from ethanol-water mixture
7. Dry and weigh product

OBSERVATIONS:
White crystalline solid obtained. Yield: 2.3g (88%).
Melting point: 134-136°C (literature: 135°C).

WASTE DISPOSAL:
Organic waste collected in halogenated waste container.
Aqueous acidic waste neutralized before disposal.""",
    },
    {
        "title": "Extraction of Caffeine from Tea Leaves",
        "content": """EXPERIMENT: Caffeine Extraction from Tea
DATE: 2024-03-20
CHEMICALS USED:
- Dichloromethane (CH2Cl2) - 30mL, CAS: 75-09-2
- Methanol (CH3OH) - 10mL, CAS: 67-56-1
- Sodium Carbonate (Na2CO3) - 5g, CAS: 497-19-8
- Black Tea Leaves - 10g
- Distilled Water - 200mL

PROCEDURE:
1. Boil 10g tea leaves in 200mL water for 15 minutes
2. Filter tea solution while hot
3. Add 5g sodium carbonate to cooled solution
4. Extract with 3 x 10mL dichloromethane
5. Combine organic layers and dry over sodium sulfate
6. Evaporate dichloromethane under reduced pressure
7. Recrystallize crude caffeine from methanol

RESULTS:
White needle-like crystals obtained.
Yield: 0.28g (2.8% from tea leaves).
Melting point: 236-238°C.

Note: Dichloromethane is a suspected carcinogen.
Consider using ethyl acetate as greener alternative.""",
    },
    {
        "title": "Oxidation of Cyclohexanol to Cyclohexanone",
        "content": """EXPERIMENT: Oxidation of Cyclohexanol
DATE: 2024-04-05
CHEMICALS USED:
- Cyclohexanol (C6H12O) - 5.0g, CAS: 108-93-0
- Sodium Dichromate (Na2Cr2O7) - 8.0g, CAS: 10588-01-9
- Sulfuric Acid (H2SO4) - 6.0mL, CAS: 7664-93-9
- Diethyl Ether (C4H10O) - 25mL, CAS: 60-29-7
- Sodium Chloride (NaCl) - 10g, CAS: 7647-14-5
- Acetone (C3H6O) - 5mL, CAS: 67-64-1

PROCEDURE:
1. Dissolve sodium dichromate in water with sulfuric acid
2. Add cyclohexanol dropwise with stirring at 30°C
3. Heat to 60°C for 30 minutes
4. Cool and extract with diethyl ether (3 x 10mL)
5. Wash organic layer with brine
6. Dry over magnesium sulfate
7. Distill to collect cyclohexanone at 155-156°C

RESULTS:
Colorless liquid obtained.
Yield: 3.6g (73%).
Boiling point: 155°C.

SAFETY NOTE:
Sodium dichromate is highly toxic and carcinogenic.
Consider using bleach (NaOCl) with acetic acid as greener alternative.
Waste chromium must be collected separately for hazardous waste disposal.""",
    },
    {
        "title": "Preparation of Biodiesel from Vegetable Oil",
        "content": """EXPERIMENT: Biodiesel Synthesis
DATE: 2024-04-12
CHEMICALS USED:
- Vegetable Oil (triglycerides) - 50mL
- Methanol (CH3OH) - 12mL, CAS: 67-56-1
- Sodium Hydroxide (NaOH) - 0.5g, CAS: 1310-73-2
- Hexane (C6H14) - 10mL, CAS: 110-54-3
- Distilled Water - 100mL

PROCEDURE:
1. Dissolve 0.5g NaOH in 12mL methanol to form methoxide
2. Heat vegetable oil to 60°C
3. Add sodium methoxide solution with vigorous stirring
4. Maintain at 60°C for 1 hour
5. Allow to separate overnight in separatory funnel
6. Remove glycerol layer (bottom)
7. Wash biodiesel with warm water (3 x 30mL)
8. Dry over sodium sulfate

RESULTS:
Upper layer: methyl esters (biodiesel) - 44mL
Lower layer: glycerol - 8mL
Conversion yield: 88%

GREEN CHEMISTRY NOTE:
This reaction demonstrates atom economy improvement.
Glycerol byproduct can be used in other processes.
Methanol is toxic — consider using ethanol from renewable sources.""",
    },
    {
        "title": "Grignard Reaction: Synthesis of Triphenylmethanol",
        "content": """EXPERIMENT: Grignard Synthesis of Triphenylmethanol
DATE: 2024-05-01
CHEMICALS USED:
- Bromobenzene (C6H5Br) - 3.0mL, CAS: 108-86-1
- Magnesium turnings (Mg) - 0.5g, CAS: 7439-95-4
- Tetrahydrofuran (C4H8O) - 20mL, CAS: 109-99-9
- Benzophenone (C13H10O) - 2.5g, CAS: 119-61-9
- Diethyl Ether (C4H10O) - 30mL, CAS: 60-29-7
- Hydrochloric Acid (HCl) - 10mL, CAS: 7647-01-0
- Ammonium Chloride (NH4Cl) - 5g, CAS: 12125-02-9
- Petroleum Ether - 15mL
- Toluene (C7H8) - 10mL, CAS: 108-88-3

PROCEDURE:
1. Place Mg turnings in anhydrous THF under nitrogen
2. Add bromobenzene dropwise to initiate Grignard formation
3. Reflux for 30 minutes until Mg dissolves
4. Add benzophenone in THF dropwise
5. Reflux for 1 hour
6. Quench with saturated NH4Cl solution
7. Extract with diethyl ether
8. Wash with dilute HCl, then water
9. Dry and evaporate solvent
10. Recrystallize from petroleum ether/toluene

RESULTS:
White crystalline solid. Yield: 2.8g (72%).
Melting point: 162-164°C.

NOTE: THF and diethyl ether are highly flammable.
Toluene is toxic — consider using cyclopentyl methyl ether as alternative.
All reactions must be performed in fume hood.""",
    },
]

KB_DOCUMENTS = [
    {
        "title": "Green Chemistry Solvent Selection Guide",
        "content": """GREEN CHEMISTRY SOLVENT SELECTION GUIDE
========================================

PRINCIPLES FOR SOLVENT SELECTION:

1. PREFER WATER as solvent whenever possible.
   Water is non-toxic, non-flammable, and inexpensive.
   Example: Aqueous reactions, micellar catalysis.

2. USE BIO-BASED SOLVENTS:
   - Ethanol (from fermentation) - Renewable, low toxicity
   - Ethyl Acetate - Biodegradable, low toxicity
   - 2-MethylTHF - Derived from renewable furfural
   - Glycerol Carbonate - From biodiesel byproduct
   - Cyrene (dihydrolevoglucosenone) - From cellulose

3. AVOID PROBLEMATIC SOLVENTS:
   - Dichloromethane - Carcinogenic, environmental hazard
   - Benzene - Carcinogenic (Group 1)
   - Carbon Tetrachloride - Ozone-depleting, toxic
   - 1,4-Dioxane - Carcinogenic, persistent
   - NMP (N-Methylpyrrolidone) - Reproductive toxicity
   - Pyridine - Toxic, unpleasant odor
   - Hexane - Neurotoxic, fossil fuel derived
   - Acetonitrile - Toxic, flammable

4. GREEN SOLVENT SUBSTITUTIONS:
   Benzene → Cyclohexane or Toluene
   Dichloromethane → Ethyl Acetate or 2-MeTHF
   Hexane → Heptane or Cyclohexane
   Pyridine → NMP or DMAP catalytic
   Diethyl Ether → 2-MeTHF or MTBE
   THF → 2-MeTHF or CPME
   DMF → NBP (N-Butylpyrrolidinone)
   DMSO → Water or propylene carbonate

5. SOLVENT RECYCLING:
   - Distillation and reuse reduces E-factor significantly
   - Aim for >90% solvent recovery
   - Consider continuous flow for in-line solvent recycling

REFERENCES:
- ACS Green Chemistry Institute Solvent Selection Guide
- Pfizer Solvent Selection Guide
- GSK Solvent Sustainability Guide
- CHEM21 Solvent Selection Guide""",
    },
    {
        "title": "12 Principles of Green Chemistry - Detailed Reference",
        "content": """THE 12 PRINCIPLES OF GREEN CHEMISTRY
======================================

PRINCIPLE 1: PREVENTION
It is better to prevent waste than to treat or clean up waste after it is formed.
- Atom economy and reaction efficiency
- Minimize byproduct formation
- Design synthetic routes with minimal steps

PRINCIPLE 2: ATOM ECONOMY
Synthetic methods should be designed to maximize incorporation of all materials used in the process into the final product.
- Calculate atom economy = (MW product / MW reactants) × 100
- Avoid protecting groups
- Use catalytic instead of stoichiometric reagents

PRINCIPLE 3: LESS HAZARDOUS SYNTHESES
Wherever practicable, synthetic methodologies should be designed to use and generate substances that possess little or no toxicity to human health and the environment.

PRINCIPLE 4: DESIGNING SAFER CHEMICALS
Chemical products should be designed to preserve efficacy of function while reducing toxicity.

PRINCIPLE 5: SAFER SOLVENTS AND AUXILIARIES
The use of auxiliary substances (solvents, separation agents, etc.) should be made unnecessary wherever possible and, when used, innocuous.

PRINCIPLE 6: DESIGN FOR ENERGY EFFICIENCY
Energy requirements should be recognized for their environmental and economic impacts and should be minimized. Synthetic methods should be conducted at ambient temperature and pressure.

PRINCIPLE 7: USE OF RENEWABLE FEEDSTOCKS
A raw material or feedstock should be renewable rather than depleting, wherever technically and economically practicable.

PRINCIPLE 8: REDUCE DERIVATIVES
Unnecessary derivatization (blocking group, protection/deprotection, temporary modification) should be avoided whenever possible.

PRINCIPLE 9: CATALYSIS
Catalytic reagents (as selective as possible) are superior to stoichiometric reagents.

PRINCIPLE 10: DESIGN FOR DEGRADATION
Chemical products should be designed so that at the end of their function they do not persist in the environment and break down into innocuous degradation products.

PRINCIPLE 11: REAL-TIME ANALYSIS FOR POLLUTION PREVENTION
Analytical methodologies need to be further developed to allow for real-time, in-process monitoring and control prior to the formation of hazardous substances.

PRINCIPLE 12: INHERENTLY SAFER CHEMISTRY FOR ACCIDENT PREVENTION
Substances and the form of a substance used in a chemical process should be chosen to minimize the potential for chemical accidents, including releases, explosions, and fires.

Reference: Anastas, P.T.; Warner, J.C. Green Chemistry: Theory and Practice, Oxford University Press, 1998.""",
    },
    {
        "title": "Toxicity and Environmental Impact of Common Laboratory Solvents",
        "content": """TOXICITY AND ENVIRONMENTAL IMPACT DATA
=========================================

SOLVENT TOXICITY CLASSIFICATION:
Based on GSK and Pfizer solvent selection guides.

CLASS 1 (RECOMMENDED - LOW HAZARD):
Water: LD50 > 90,000 mg/kg, no environmental concern
Ethanol: LD50 7,060 mg/kg, readily biodegradable
Ethyl Acetate: LD50 5,620 mg/kg, readily biodegradable
Isopropanol: LD50 5,045 mg/kg, readily biodegradable
Acetone: LD50 5,800 mg/kg, readily biodegradable

CLASS 2 (USABLE - MODERATE HAZARD):
Methanol: LD50 1,187 mg/kg, readily biodegradable, toxic by ingestion
Cyclohexane: LD50 3,960 mg/kg, slowly biodegradable
Heptane: LD50 15,000 mg/kg, slowly biodegradable
Toluene: LD50 636 mg/kg, moderately biodegradable, neurotoxic

CLASS 3 (PROBLEMATIC - HIGH HAZARD):
Benzene: LD50 930 mg/kg, carcinogenic (IARC Group 1), persistent
Dichloromethane: LD50 1,600 mg/kg, carcinogenic (IARC Group 2A)
Chloroform: LD50 908 mg/kg, carcinogenic (IARC Group 2B)
1,4-Dioxane: LD50 5,178 mg/kg, carcinogenic (IARC Group 2B)
Carbon Tetrachloride: LD50 2,350 mg/kg, ozone depleter, carcinogenic
Hexane: LD50 15,800 mg/kg, neurotoxic, persistent
Pyridine: LD50 891 mg/kg, toxic, persistent

ENVIRONMENTAL PERSISTENCE:
Readily biodegradable: Degrades >60% in 28 days (OECD 301)
Inherently biodegradable: Shows evidence of biodegradation
Persistent: No significant biodegradation

BIOACCUMULATION POTENTIAL (LogP):
Low: LogP < 3
Medium: LogP 3-5
High: LogP > 5

REFERENCE DATA SOURCES:
- PubChem (pubchem.ncbi.nlm.nih.gov)
- EPA CompTox Dashboard
- OECD SIDS Database
- GSK Solvent Sustainability Guide (2011)""",
    },
]


def create_pdf(title, body, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 15, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, body)
    pdf.output(str(SAMPLES_DIR / filename))


def main():
    for i, exp in enumerate(EXPERIMENTS, 1):
        fn = f"experiment_{i}.pdf"
        create_pdf(exp["title"], exp["content"], fn)
        print(f"Created: {fn}")

    for i, doc in enumerate(KB_DOCUMENTS, 1):
        fn = f"knowledge_{i}.pdf"
        create_pdf(doc["title"], doc["content"], fn)
        print(f"Created: {fn}")

    print(f"\nDone! {len(EXPERIMENTS)} experiment PDFs + {len(KB_DOCUMENTS)} knowledge PDFs in {SAMPLES_DIR}/")


if __name__ == "__main__":
    main()
