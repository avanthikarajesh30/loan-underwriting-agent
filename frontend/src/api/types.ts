export interface LoanApplication {
  id: string;
  applicant_name: string;
  ssn_last4: string;
  annual_income: number;
  employment_years: number;
  credit_score: number;
  debt_to_income: number;
  loan_amount: number;
  loan_purpose: string;
  property_value: number | null;
  existing_debts: number;
  payment_history_delinquencies: number;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface ApplicationCreate {
  applicant_name: string;
  ssn_last4: string;
  annual_income: number;
  employment_years: number;
  credit_score: number;
  debt_to_income: number;
  loan_amount: number;
  loan_purpose: string;
  property_value?: number | null;
  existing_debts: number;
  payment_history_delinquencies: number;
}

export interface AgentTrace {
  id: string;
  agent_name: string;
  input_data: string | null;
  output_data: string | null;
  reasoning: string | null;
  execution_time_ms: number | null;
  created_at: string;
}

export interface Decision {
  id: string;
  application_id: string;
  decision: 'approved' | 'denied' | 'manual_review';
  confidence: number;
  credit_risk_score: number | null;
  fraud_score: number | null;
  compliance_passed: boolean | null;
  reasoning_summary: string | null;
  llm_provider_used: string | null;
  decided_at: string;
  traces: AgentTrace[];
}

export interface ModelStatus {
  models_loaded: boolean;
  credit_risk: { loaded: boolean; checkpoint: string };
  fraud_detection: { loaded: boolean; checkpoint: string; threshold: number };
  device: string;
}

export interface LLMProvider {
  name: string;
  configured: boolean;
  model: string;
  base_url?: string;
}
