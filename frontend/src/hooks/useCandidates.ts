import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { AxiosError } from "axios";

interface ApiErrorResponse {
  detail?: string;
}
import {
  fetchCandidates,
  fetchCandidate,
  deleteCandidate,
  uploadResume,
  semanticSearch,
  fetchCandidateStats,
  analyzeResume,
  analyzeSkillGap,
  analyzeCompanyFit,
  analyzeHiringRisk,
  generateInterviewQuestions,
  runFullAnalysis,
} from "@/services/candidateService";
import type { CandidateListParams, AIAnalysisRequest } from "@/types/candidate";

// ─── Query Keys ───────────────────────────────────────

export const candidateKeys = {
  all: ["candidates"] as const,
  lists: () => [...candidateKeys.all, "list"] as const,
  list: (params: CandidateListParams) => [...candidateKeys.lists(), params] as const,
  details: () => [...candidateKeys.all, "detail"] as const,
  detail: (id: string) => [...candidateKeys.details(), id] as const,
  stats: () => [...candidateKeys.all, "stats"] as const,
  search: (query: string) => [...candidateKeys.all, "search", query] as const,
};

// ─── List / Paginated ─────────────────────────────────

export function useCandidates(params: CandidateListParams) {
  return useQuery({
    queryKey: candidateKeys.list(params),
    queryFn: () => fetchCandidates(params),
    placeholderData: (prev) => prev,
  });
}

// ─── Single Candidate ─────────────────────────────────

export function useCandidate(id: string) {
  return useQuery({
    queryKey: candidateKeys.detail(id),
    queryFn: () => fetchCandidate(id),
    enabled: !!id,
  });
}

// ─── Stats ────────────────────────────────────────────

export function useCandidateStats() {
  return useQuery({
    queryKey: candidateKeys.stats(),
    queryFn: fetchCandidateStats,
  });
}

// ─── Delete ───────────────────────────────────────────

export function useDeleteCandidate() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: deleteCandidate,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: candidateKeys.lists() });
      toast.success("Candidate deleted successfully");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to delete candidate");
    },
  });
}

// ─── Resume Upload ────────────────────────────────────

export function useUploadResume() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ file, jobId, onProgress }: { file: File; jobId?: string; onProgress?: (pct: number) => void }) =>
      uploadResume(file, jobId, onProgress),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: candidateKeys.all });
      toast.success(`Resume uploaded & parsed for ${data.candidate.name || "Candidate"}`);
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to parse uploaded resume");
    },
  });
}

// ─── Semantic Search ──────────────────────────────────

export function useSemanticSearch(query: string, limit = 10) {
  return useQuery({
    queryKey: candidateKeys.search(query),
    queryFn: () => semanticSearch(query, limit),
    enabled: query.length >= 3,
  });
}

// ─── AI Analysis Mutations ────────────────────────────

export function useResumeAnalysis() {
  return useMutation({ mutationFn: (req: AIAnalysisRequest) => analyzeResume(req) });
}

export function useSkillGapAnalysis() {
  return useMutation({ mutationFn: (req: AIAnalysisRequest) => analyzeSkillGap(req) });
}

export function useCompanyFitAnalysis() {
  return useMutation({ mutationFn: (req: AIAnalysisRequest) => analyzeCompanyFit(req) });
}

export function useHiringRiskAnalysis() {
  return useMutation({ mutationFn: (req: AIAnalysisRequest) => analyzeHiringRisk(req) });
}

export function useInterviewQuestions() {
  return useMutation({ mutationFn: (req: AIAnalysisRequest) => generateInterviewQuestions(req) });
}

export function useFullAnalysis() {
  return useMutation({ mutationFn: (req: AIAnalysisRequest) => runFullAnalysis(req) });
}
