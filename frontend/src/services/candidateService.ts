import { api } from "@/services/api";
import type {
  CandidateListParams,
  CandidateListResponse,
  CandidateResponse,
  CandidateSummaryResponse,
  CandidateStatsResponse,
  ResumeParseResponse,
  FullAnalysisResponse,
  AIAnalysisRequest,
  AgentResponse,
} from "@/types/candidate";

// ─── Candidate CRUD ───────────────────────────────────

export async function fetchCandidates(params: CandidateListParams): Promise<CandidateListResponse> {
  const { data } = await api.get<CandidateListResponse>("/candidates", { params });
  return data;
}

export async function fetchCandidate(id: string): Promise<CandidateResponse> {
  const { data } = await api.get<CandidateResponse>(`/candidates/${id}`);
  return data;
}

export async function deleteCandidate(id: string): Promise<void> {
  await api.delete(`/candidates/${id}`);
}

export async function updateCandidate(id: string, body: Partial<CandidateResponse>): Promise<CandidateResponse> {
  const { data } = await api.patch<CandidateResponse>(`/candidates/${id}`, body);
  return data;
}

// ─── Resume Upload ────────────────────────────────────

export async function uploadResume(
  file: File,
  jobId?: string,
  onProgress?: (pct: number) => void
): Promise<ResumeParseResponse> {
  const form = new FormData();
  form.append("file", file);

  const params = jobId ? { job_id: jobId } : {};

  const { data } = await api.post<ResumeParseResponse>("/candidates/upload-resume", form, {
    params,
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded * 100) / e.total));
      }
    },
  });
  return data;
}

// ─── Semantic Search ──────────────────────────────────

export async function semanticSearch(query: string, limit = 10): Promise<CandidateSummaryResponse[]> {
  const { data } = await api.get<CandidateSummaryResponse[]>("/candidates/search/semantic", {
    params: { query, limit },
  });
  return data;
}

// ─── Statistics ───────────────────────────────────────

export async function fetchCandidateStats(): Promise<CandidateStatsResponse> {
  const { data } = await api.get<CandidateStatsResponse>("/candidates/stats/overview");
  return data;
}

// ─── AI Agent Endpoints ───────────────────────────────

export async function analyzeResume(req: AIAnalysisRequest): Promise<AgentResponse> {
  const { data } = await api.post<AgentResponse>("/ai/resume-analysis", req);
  return data;
}

export async function analyzeSkillGap(req: AIAnalysisRequest): Promise<AgentResponse> {
  const { data } = await api.post<AgentResponse>("/ai/skill-gap", req);
  return data;
}

export async function analyzeCompanyFit(req: AIAnalysisRequest): Promise<AgentResponse> {
  const { data } = await api.post<AgentResponse>("/ai/company-fit", req);
  return data;
}

export async function analyzeHiringRisk(req: AIAnalysisRequest): Promise<AgentResponse> {
  const { data } = await api.post<AgentResponse>("/ai/hiring-risk", req);
  return data;
}

export async function generateInterviewQuestions(req: AIAnalysisRequest): Promise<AgentResponse> {
  const { data } = await api.post<AgentResponse>("/ai/interview-questions", req);
  return data;
}

export async function runFullAnalysis(req: AIAnalysisRequest): Promise<FullAnalysisResponse> {
  const { data } = await api.post<FullAnalysisResponse>("/ai/analyze-all", req);
  return data;
}
