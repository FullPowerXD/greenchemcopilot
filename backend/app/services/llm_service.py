import httpx
import json
from typing import List, Dict, Optional
from app.config import settings


SYSTEM_PROMPT = """You are GreenChem Copilot, an expert AI assistant specialized in green chemistry analysis.
You help chemists identify safer, more environmentally friendly alternatives to chemical compounds used in experiments.

For each analysis, provide:
1. Safer alternatives to detected chemicals
2. Environmental impact recommendations
3. Process optimization suggestions

Each recommendation must include:
- Scientific explanation
- Source/reference
- Confidence level (HIGH, MEDIUM, LOW)

Focus on the 12 Principles of Green Chemistry:
1. Prevention
2. Atom Economy
3. Less Hazardous Chemical Syntheses
4. Designing Safer Chemicals
5. Safer Solvents and Auxiliaries
6. Design for Energy Efficiency
7. Use of Renewable Feedstocks
8. Reduce Derivatives
9. Catalysis
10. Design for Degradation
11. Real-time Analysis for Pollution Prevention
12. Inherently Safer Chemistry for Accident Prevention"""


class LLMService:
    def __init__(self):
        self.api_key = settings.openrouter_api_key
        self.model = settings.llm_model
        self.base_url = settings.openrouter_base_url

    async def generate_recommendations(
        self,
        chemicals: List[Dict],
        rag_context: List[Dict],
    ) -> List[Dict]:
        if not self.api_key or self.api_key == "":
            return self._fallback_recommendations(chemicals)

        chemicals_str = "\n".join([
            f"- {c.get('name', 'Unknown')} (CAS: {c.get('cas', 'N/A')})"
            for c in chemicals
        ])

        rag_str = "\n\n".join([
            f"[Source {i+1}]: {r['content'][:500]}"
            for i, r in enumerate(rag_context)
        ]) if rag_context else "No external knowledge base context available."

        user_prompt = f"""Analyze the following chemicals detected in a chemistry experiment and provide green chemistry recommendations.

Detected Chemicals:
{chemicals_str}

Retrieved Knowledge:
{rag_str}

For EACH chemical, provide 2-3 different alternative recommendations with clear explanations of WHY each alternative is a good choice. Cover different aspects:
1. Safer alternative solvents or reagents
2. Process improvements or modifications
3. Environmental impact reduction strategies

Format your response as a JSON array of objects with fields:
- chemical_name: string (the original chemical)
- alternative: string (the suggested alternative or improvement)
- explanation: string (detailed scientific explanation of WHY this alternative is a good choice for this specific experiment)
- source: string (reference or literature source)
- confidence: string (HIGH/MEDIUM/LOW)
- recommendation_type: string (alternative / environmental / process)

IMPORTANT: Provide 2-3 entries per chemical (each with a different alternative or suggestion)."""

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.3,
                        "max_tokens": 2000,
                    },
                )
                if resp.status_code == 200:
                    content = resp.json()["choices"][0]["message"]["content"]
                    return self._parse_response(content, chemicals)
                return self._fallback_recommendations(chemicals)
        except Exception:
            return self._fallback_recommendations(chemicals)

    def _parse_response(self, content: str, chemicals: List[Dict]) -> List[Dict]:
        try:
            json_start = content.find("[")
            json_end = content.rfind("]") + 1
            if json_start >= 0 and json_end > json_start:
                data = json.loads(content[json_start:json_end])
                return data
        except (json.JSONDecodeError, ValueError):
            pass
        return self._fallback_recommendations(chemicals)

    def _fallback_recommendations(self, chemicals: List[Dict]) -> List[Dict]:
        from app.services.scoring_engine import ScoringEngine
        results = []
        for chem in chemicals:
            chem_name = chem.get("name", "")
            alt = ScoringEngine.get_alternative(chem_name)

            if alt:
                results.append({
                    "chemical_name": chem_name,
                    "alternative": f"Replace {chem_name} with {alt['alternative']}",
                    "explanation": f"{alt['reason']}. This substitution can significantly reduce the environmental footprint of the experiment while maintaining reaction efficiency.",
                    "source": "Green Chemistry Solvent Selection Guide",
                    "confidence": "HIGH",
                    "recommendation_type": "alternative",
                })

            results.append({
                "chemical_name": chem_name,
                "alternative": f"Use {chem_name} in catalytic amounts instead of stoichiometric",
                "explanation": f"Using {chem_name} in catalytic rather than stoichiometric quantities reduces waste generation and improves atom economy. This approach aligns with Principle 9 (Catalysis) of Green Chemistry, making the overall process more sustainable.",
                "source": "12 Principles of Green Chemistry - Anastas & Warner",
                "confidence": "MEDIUM",
                "recommendation_type": "process",
            })

            results.append({
                "chemical_name": chem_name,
                "alternative": "Implement solvent recycling and recovery system",
                "explanation": "Solvent recovery and recycling reduces chemical waste, lowers material costs, and minimizes environmental release. Even 70-80% recovery significantly improves the overall green score of the experiment.",
                "source": "Green Chemistry: Theory and Practice - Anastas & Warner",
                "confidence": "HIGH",
                "recommendation_type": "environmental",
            })

            results.append({
                "chemical_name": chem_name,
                "alternative": "Optimize reaction conditions to reduce {chem_name} usage",
                "explanation": f"Carefully optimizing temperature, pressure, and reaction time can minimize the required amount of {chem_name}. DOE (Design of Experiments) methodology can identify optimal conditions with minimal experimentation.",
                "source": "Process Optimization in Green Chemistry - ACS Publications",
                "confidence": "MEDIUM",
                "recommendation_type": "process",
            })

            results.append({
                "chemical_name": chem_name,
                "alternative": f"Consider bio-based or renewable alternative to {chem_name}",
                "explanation": f"Bio-based alternatives to {chem_name} are increasingly available and can reduce dependency on fossil fuel-derived chemicals. This substitution supports Principle 7 (Use of Renewable Feedstocks).",
                "source": "Renewable Feedstocks in Chemical Synthesis - RSC Publishing",
                "confidence": "LOW",
                "recommendation_type": "alternative",
            })
        return results


llm_service = LLMService()
