// ─── Candidate Types (mirrors backend schemas) ───────

export interface ExperienceEntry {
  company?: string;
  title?: string;
  location?: string;
  start_date?: string;
  end_date?: string;
  duration_months?: number;
  description?: string;
  technologies: string[];
}

export interface EducationEntry {
  institution?: string;
  degree?: string;
  field_of_study?: string;
  start_year?: number;
  end_year?: number;
  gpa?: string;
}

export interface ProjectEntry {
  name?: string;
  description?: string;
  technologies: string[];
  url?: string;
}

export interface CertificationEntry {
  name?: string;
  issuer?: string;
  year?: number;
  credential_id?: string;
}

export interface CandidateResponse {
  id: string;
  user_id?: string;
  resume_file_name?: string;
  resume_file_type?: string;
  name?: string;
  email?: string;
  phone?: string;
  location?: string;
  summary?: string;
  skills: string[];
  experience: ExperienceEntry[];
  education: EducationEntry[];
  projects: ProjectEntry[];
  certifications: CertificationEntry[];
  achievements: string[];
  languages: string[];
  github_url?: string;
  linkedin_url?: string;
  portfolio_url?: string;
  total_experience_years?: number;
  skill_count?: number;
  is_parsed: boolean;
  parsing_error?: string;
  created_at: string;
  updated_at: string;
}

export interface CandidateSummaryResponse {
  id: string;
  name?: string;
  email?: string;
  skills: string[];
  total_experience_years?: number;
  education: EducationEntry[];
  is_parsed: boolean;
  created_at: string;
}

export interface CandidateListResponse {
  candidates: CandidateSummaryResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ResumeParseResponse {
  candidate: CandidateResponse;
  parsing_details: Record<string, unknown>;
  message: string;
}

export interface CandidateStatsResponse {
  total_candidates: number;
  parsed_candidates: number;
  top_skills: { skill: string; count: number }[];
  avg_experience_years: number;
  education_distribution: Record<string, number>;
}

export interface CandidateListParams {
  page?: number;
  page_size?: number;
  search?: string;
  skills?: string;
  min_experience?: number;
  is_parsed?: boolean;
}

// ─── AI Agent Response Types ──────────────────────────

export interface AgentResponse {
  score: number;
  confidence: number;
  explanation: string;
  evidence: string[];
  recommendations: string[];
}

export interface DecisionResponse extends AgentResponse {
  decision: "Strong Hire" | "Hire" | "Borderline" | "Reject";
}

export interface FullAnalysisResponse {
  candidate_id: string;
  job_id: string;
  reports: Record<string, AgentResponse>;
  decision: DecisionResponse;
}

export interface AIAnalysisRequest {
  candidate_id: string;
  job_id: string;
  candidate_text: string;
  job_text: string;
}

// ─── Timeline Event ──────────────────────────────────

export interface TimelineEvent {
  id: string;
  type: "resume_uploaded" | "resume_parsed" | "ai_analysis" | "interview_scheduled" | "hiring_decision";
  title: string;
  description: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}
