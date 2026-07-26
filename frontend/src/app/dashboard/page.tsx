"use client";

import { useDashboardData } from "@/hooks/useDashboard";
import {
  KPICards,
  HiringFunnel,
  CandidateStatsPanel,
  JobStatsPanel,
  AIUsagePanel,
  RecentActivityFeed,
  QuickActions,
  DashboardSkeleton,
} from "@/features/dashboard";
import { Button } from "@/components/ui/button";
import { Sparkles, RefreshCw, AlertCircle } from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const { candidateStats, jobStats, recentCandidates, recentJobs, isLoading, isError } = useDashboardData();

  if (isLoading) {
    return <DashboardSkeleton />;
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
            Recruitment Operations <Sparkles className="h-5 w-5 text-violet-500" />
          </h1>
          <p className="text-sm text-muted-foreground">
            Real-time hiring metrics, multi-agent intelligence, and candidate pipelines.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Link href="/candidates">
            <Button size="sm">
              <Sparkles className="h-4 w-4 mr-2" /> Upload Resume
            </Button>
          </Link>
        </div>
      </div>

      {/* Error state alert */}
      {isError && (
        <div className="p-4 bg-destructive/10 border border-destructive/20 rounded-lg flex items-center justify-between text-xs text-destructive">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4" />
            <span>Could not load live analytics from server. Showing fallback views.</span>
          </div>
          <Button variant="ghost" size="sm" onClick={() => window.location.reload()}>
            <RefreshCw className="h-3.5 w-3.5 mr-1" /> Retry
          </Button>
        </div>
      )}

      {/* KPI Cards */}
      <KPICards
        candidateStats={candidateStats.data}
        jobStats={jobStats.data}
        isLoading={candidateStats.isLoading || jobStats.isLoading}
      />

      {/* Candidate Analytics & Hiring Funnel */}
      <div className="grid gap-6 grid-cols-1 lg:grid-cols-5">
        <CandidateStatsPanel candidateStats={candidateStats.data} isLoading={candidateStats.isLoading} />
        <HiringFunnel jobStats={jobStats.data} isLoading={jobStats.isLoading} />
      </div>

      {/* Job Breakdown, AI Usage, Quick Actions */}
      <div className="grid gap-6 grid-cols-1 lg:grid-cols-3">
        <JobStatsPanel jobStats={jobStats.data} isLoading={jobStats.isLoading} />
        <AIUsagePanel />
        <QuickActions />
      </div>

      {/* Live Activity Feed */}
      <RecentActivityFeed
        recentCandidates={recentCandidates.data?.candidates}
        recentJobs={recentJobs.data?.jobs}
        isLoading={recentCandidates.isLoading || recentJobs.isLoading}
      />
    </div>
  );
}
