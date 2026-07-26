// ─── Job Types (mirrors backend schemas) ─────────────

export enum JobStatus {
  DRAFT = "draft",
  ACTIVE = "active",
  PAUSED = "paused",
  CLOSED = "closed",
  ARCHIVED = "archived",
}

export enum WorkMode {
  REMOTE = "remote",
  ONSITE = "onsite",
  HYBRID = "hybrid",
}

export enum ApplicationStatus {
  APPLIED = "applied",
  SCREENING = "screening",
  SHORTLISTED = "shortlisted",
  INTERVIEW = "interview",
  ASSESSMENT = "assessment",
  OFFERED = "offered",
  HIRED = "hired",
  REJECTED = "rejected",
  WITHDRAWN = "withdrawn",
}

// ─── Response Types ──────────────────────────────────

export interface JobResponse {
  id: string;
  title: string;
  department?: string;
  location?: string;
  description: string;
  responsibilities?: string;
  required_skills: string[];
  preferred_skills: string[];
  tools_technologies: string[];
  experience_min?: number;
  experience_max?: number;
  education_level?: string;
  certifications_required: string[];
  salary_min?: number;
  salary_max?: number;
  salary_currency: string;
  work_mode: WorkMode;
  employment_type: string;
  status: JobStatus;
  ai_extracted_skills?: Record<string, unknown>;
  ai_extracted_responsibilities?: string[];
  ai_extracted_qualifications?: string[];
  jd_file_path?: string;
  created_by: string;
  created_at: string;
  updated_at: string;
  closes_at?: string;
}

export interface JobSummaryResponse {
  id: string;
  title: string;
  department?: string;
  location?: string;
  work_mode: WorkMode;
  status: JobStatus;
  required_skills: string[];
  experience_min?: number;
  experience_max?: number;
  application_count: number;
  created_at: string;
}

export interface JobListResponse {
  jobs: JobSummaryResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ApplicationResponse {
  id: string;
  job_id: string;
  candidate_id: string;
  status: ApplicationStatus;
  match_score?: number;
  recruiter_notes?: string;
  rejection_reason?: string;
  applied_at: string;
  updated_at: string;
}

export interface HiringTeamMemberResponse {
  id: string;
  user_id: string;
  role_in_hiring: string;
  added_at: string;
}

export interface JobStatsResponse {
  total_jobs: number;
  active_jobs: number;
  total_applications: number;
  avg_applications_per_job: number;
  jobs_by_department: Record<string, number>;
  jobs_by_status: Record<string, number>;
}

// ─── Request Types ───────────────────────────────────

export interface CreateJobRequest {
  title: string;
  department?: string;
  location?: string;
  description: string;
  responsibilities?: string;
  required_skills?: string[];
  preferred_skills?: string[];
  tools_technologies?: string[];
  experience_min?: number;
  experience_max?: number;
  education_level?: string;
  certifications_required?: string[];
  salary_min?: number;
  salary_max?: number;
  salary_currency?: string;
  work_mode?: WorkMode;
  employment_type?: string;
  closes_at?: string;
}

export interface UpdateJobRequest {
  title?: string;
  department?: string;
  location?: string;
  description?: string;
  responsibilities?: string;
  required_skills?: string[];
  preferred_skills?: string[];
  tools_technologies?: string[];
  experience_min?: number;
  experience_max?: number;
  education_level?: string;
  certifications_required?: string[];
  salary_min?: number;
  salary_max?: number;
  salary_currency?: string;
  work_mode?: WorkMode;
  employment_type?: string;
  status?: JobStatus;
  closes_at?: string;
}

export interface UpdateApplicationStatusRequest {
  status: ApplicationStatus;
  recruiter_notes?: string;
  rejection_reason?: string;
}

export interface JobListParams {
  page?: number;
  page_size?: number;
  status?: JobStatus;
  department?: string;
  work_mode?: WorkMode;
  search?: string;
}
