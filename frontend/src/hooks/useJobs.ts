import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { AxiosError } from "axios";

interface ApiErrorResponse {
  detail?: string;
}
import {
  fetchJobs,
  fetchJob,
  createJob,
  updateJob,
  deleteJob,
  applyToJob,
  fetchJobApplications,
  updateApplicationStatus,
  fetchJobStats,
} from "@/services/jobService";
import type {
  JobListParams,
  CreateJobRequest,
  UpdateJobRequest,
  UpdateApplicationStatusRequest,
} from "@/types/job";

// ─── Query Keys ───────────────────────────────────────

export const jobKeys = {
  all: ["jobs"] as const,
  lists: () => [...jobKeys.all, "list"] as const,
  list: (params: JobListParams) => [...jobKeys.lists(), params] as const,
  details: () => [...jobKeys.all, "detail"] as const,
  detail: (id: string) => [...jobKeys.details(), id] as const,
  stats: () => [...jobKeys.all, "stats"] as const,
  applications: (jobId: string) => [...jobKeys.all, "applications", jobId] as const,
};

// ─── List / Paginated ─────────────────────────────────

export function useJobs(params: JobListParams) {
  return useQuery({
    queryKey: jobKeys.list(params),
    queryFn: () => fetchJobs(params),
    placeholderData: (prev) => prev,
  });
}

// ─── Single Job ───────────────────────────────────────

export function useJob(id: string) {
  return useQuery({
    queryKey: jobKeys.detail(id),
    queryFn: () => fetchJob(id),
    enabled: !!id,
  });
}

// ─── Stats ────────────────────────────────────────────

export function useJobStats() {
  return useQuery({
    queryKey: jobKeys.stats(),
    queryFn: fetchJobStats,
  });
}

// ─── Create ───────────────────────────────────────────

export function useCreateJob() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: CreateJobRequest) => createJob(body),
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: jobKeys.lists() });
      qc.invalidateQueries({ queryKey: jobKeys.stats() });
      toast.success(`Job "${data.title}" created successfully!`);
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to create job opening.");
    },
  });
}

// ─── Update ───────────────────────────────────────────

export function useUpdateJob() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: UpdateJobRequest }) => updateJob(id, body),
    onSuccess: (_data, variables) => {
      qc.invalidateQueries({ queryKey: jobKeys.detail(variables.id) });
      qc.invalidateQueries({ queryKey: jobKeys.lists() });
      qc.invalidateQueries({ queryKey: jobKeys.stats() });
      toast.success("Job updated successfully.");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to update job.");
    },
  });
}

// ─── Delete (Archive) ─────────────────────────────────

export function useDeleteJob() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: deleteJob,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: jobKeys.lists() });
      qc.invalidateQueries({ queryKey: jobKeys.stats() });
      toast.success("Job archived successfully.");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to archive job.");
    },
  });
}

// ─── Apply to Job ─────────────────────────────────────

export function useApplyToJob() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ jobId, candidateId }: { jobId: string; candidateId: string }) =>
      applyToJob(jobId, candidateId),
    onSuccess: (_data, variables) => {
      qc.invalidateQueries({ queryKey: jobKeys.applications(variables.jobId) });
      qc.invalidateQueries({ queryKey: jobKeys.stats() });
      toast.success("Application submitted successfully.");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to submit application.");
    },
  });
}

// ─── Job Applications ─────────────────────────────────

export function useJobApplications(jobId: string, status?: string) {
  return useQuery({
    queryKey: [...jobKeys.applications(jobId), status],
    queryFn: () => fetchJobApplications(jobId, status),
    enabled: !!jobId,
  });
}

// ─── Update Application Status ────────────────────────

export function useUpdateApplicationStatus(jobId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      applicationId,
      body,
    }: {
      applicationId: string;
      body: UpdateApplicationStatusRequest;
    }) => updateApplicationStatus(applicationId, body),
    onSuccess: (_data, variables) => {
      qc.invalidateQueries({ queryKey: jobKeys.applications(jobId) });
      qc.invalidateQueries({ queryKey: jobKeys.stats() });
      toast.success(`Candidate status updated to: ${variables.body.status}.`);
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to update application status.");
    },
  });
}
