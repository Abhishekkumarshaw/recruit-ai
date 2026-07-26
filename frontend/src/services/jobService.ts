import { api } from "@/services/api";
import type {
  JobListParams,
  JobListResponse,
  JobResponse,
  JobStatsResponse,
  ApplicationResponse,
  CreateJobRequest,
  UpdateJobRequest,
  UpdateApplicationStatusRequest,
} from "@/types/job";

// ─── Job CRUD ─────────────────────────────────────────

export async function fetchJobs(params: JobListParams): Promise<JobListResponse> {
  const { data } = await api.get<JobListResponse>("/jobs", { params });
  return data;
}

export async function fetchJob(id: string): Promise<JobResponse> {
  const { data } = await api.get<JobResponse>(`/jobs/${id}`);
  return data;
}

export async function createJob(body: CreateJobRequest): Promise<JobResponse> {
  const { data } = await api.post<JobResponse>("/jobs", body);
  return data;
}

export async function updateJob(id: string, body: UpdateJobRequest): Promise<JobResponse> {
  const { data } = await api.patch<JobResponse>(`/jobs/${id}`, body);
  return data;
}

export async function deleteJob(id: string): Promise<void> {
  await api.delete(`/jobs/${id}`);
}

// ─── Applications ─────────────────────────────────────

export async function applyToJob(jobId: string, candidateId: string): Promise<ApplicationResponse> {
  const { data } = await api.post<ApplicationResponse>(`/jobs/${jobId}/apply`, {
    candidate_id: candidateId,
  });
  return data;
}

export async function fetchJobApplications(
  jobId: string,
  status?: string
): Promise<ApplicationResponse[]> {
  const params = status ? { status } : {};
  const { data } = await api.get<ApplicationResponse[]>(`/jobs/${jobId}/applications`, { params });
  return data;
}

export async function updateApplicationStatus(
  applicationId: string,
  body: UpdateApplicationStatusRequest
): Promise<ApplicationResponse> {
  const { data } = await api.patch<ApplicationResponse>(
    `/applications/${applicationId}`,
    body
  );
  return data;
}

// ─── JD File Upload ───────────────────────────────────

export async function uploadJDFile(
  jobId: string,
  file: File,
  onProgress?: (pct: number) => void
): Promise<JobResponse> {
  const form = new FormData();
  form.append("file", file);

  const { data } = await api.post<JobResponse>(`/jobs/${jobId}/upload-jd`, form, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded * 100) / e.total));
      }
    },
  });
  return data;
}

// ─── Statistics ───────────────────────────────────────

export async function fetchJobStats(): Promise<JobStatsResponse> {
  const { data } = await api.get<JobStatsResponse>("/jobs/stats/overview");
  return data;
}
