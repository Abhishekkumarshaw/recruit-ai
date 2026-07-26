import { useQuery } from "@tanstack/react-query";
import { fetchCandidateStats, fetchCandidates } from "@/services/candidateService";
import { fetchJobStats, fetchJobs } from "@/services/jobService";
import { candidateKeys } from "@/hooks/useCandidates";
import { jobKeys } from "@/hooks/useJobs";

// ─── Dashboard Query Keys ────────────────────────────

export const dashboardKeys = {
  all: ["dashboard"] as const,
  overview: () => [...dashboardKeys.all, "overview"] as const,
};

// ─── Combined Dashboard Data Hook ────────────────────

export function useDashboardData() {
  const candidateStats = useQuery({
    queryKey: candidateKeys.stats(),
    queryFn: fetchCandidateStats,
    staleTime: 2 * 60 * 1000, // 2 minutes
  });

  const jobStats = useQuery({
    queryKey: jobKeys.stats(),
    queryFn: fetchJobStats,
    staleTime: 2 * 60 * 1000,
  });

  // Fetch recent candidates for activity feed (most recent first)
  const recentCandidates = useQuery({
    queryKey: [...candidateKeys.lists(), { page: 1, page_size: 5 }],
    queryFn: () => fetchCandidates({ page: 1, page_size: 5 }),
    staleTime: 2 * 60 * 1000,
  });

  // Fetch recent jobs for activity feed (most recent first)
  const recentJobs = useQuery({
    queryKey: [...jobKeys.lists(), { page: 1, page_size: 5 }],
    queryFn: () => fetchJobs({ page: 1, page_size: 5 }),
    staleTime: 2 * 60 * 1000,
  });

  return {
    candidateStats,
    jobStats,
    recentCandidates,
    recentJobs,
    isLoading:
      candidateStats.isLoading ||
      jobStats.isLoading ||
      recentCandidates.isLoading ||
      recentJobs.isLoading,
    isError: candidateStats.isError || jobStats.isError,
    error: candidateStats.error || jobStats.error,
  };
}
