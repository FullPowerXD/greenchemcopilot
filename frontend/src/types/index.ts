export interface Chemical {
  id: number
  name: string
  formula: string | null
  cas_number: string | null
  smiles: string | null
  concentration: string | null
  toxicity_score: number
  environmental_score: number
  biodegradability_score: number
  green_score: number
  pubchem_cid: number | null
  risk_level: string
  molecular_weight: number | null
  log_p: number | null
  h_bond_donors: number | null
  h_bond_acceptors: number | null
  rotatable_bonds: number | null
  deepchem_toxicity: number | null
  deepchem_env_hazard: number | null
  e_factor?: number
  atom_economy?: number
  waste_score?: number
  energy_score?: number
  yield_score?: number
}

export interface Recommendation {
  id: number
  recommendation_type: string
  title: string
  description: string
  scientific_explanation: string
  source_chunk: string | null
  confidence_score: number
  uncertainty_level: string
  limitations: string | null
  scientific_source: string | null
  is_validated: string
  validation_status: string
  validation_message: string | null
  chemical_id: number | null
  prompt_version: string
}

export interface AuditEntry {
  step_name: string
  step_order: number
  input_data: string | null
  output_data: string | null
  created_at: string | null
}

export interface Analysis {
  id: number
  title: string
  status: string
  pdf_filename: string | null
  extracted_text: string | null
  human_decision: string | null
  decision_notes: string | null
  overall_green_score: number | null
  docx_score: number | null
  atom_economy: number | null
  waste_score: number | null
  energy_score: number | null
  yield_score: number | null
  e_factor: number | null
  created_at: string
  updated_at: string
  chemicals: Chemical[]
  recommendations: Recommendation[]
  audit_trail: AuditEntry[]
}

export interface AnalysisListItem {
  id: number
  title: string
  status: string
  overall_green_score: number | null
  created_at: string
}

export interface KnowledgeDoc {
  id: number
  filename: string
  document_type: string
  chunk_count: number
  created_at: string
}

export interface KnowledgeStats {
  total_documents: number
  total_chunks: number
  document_types: Record<string, number>
}
