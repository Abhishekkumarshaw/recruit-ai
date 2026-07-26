import { fetchCandidateStats } from "@/services/candidateService";
import { fetchJobStats } from "@/services/jobService";

export async function fetchDashboardData() {
  const [candidateStats, jobStats] = await Promise.all([
    fetchCandidateStats(),
    fetchJobStats(),
  ]);
  return { candidateStats, jobStats };
}
