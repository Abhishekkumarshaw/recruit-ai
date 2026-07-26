"use client";

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { JobStatsResponse } from "@/types/job";
import { Filter } from "lucide-react";

interface StageData {
  stage: string;
  count: number;
  color: string;
  percentage: number;
}

interface HiringFunnelProps {
  jobStats?: JobStatsResponse;
  isLoading?: boolean;
}

const STATUS_COLORS: Record<string, string> = {
  applied: "bg-blue-500",
  screening: "bg-indigo-500",
  shortlisted: "bg-violet-500",
  interview: "bg-purple-500",
  assessment: "bg-orange-500",
  offered: "bg-amber-500",
  hired: "bg-emerald-500",
  rejected: "bg-rose-500",
};

const STATUS_LABELS: Record<string, string> = {
  applied: "Applied",
  screening: "Screening",
  shortlisted: "Shortlisted",
  interview: "Interview",
  assessment: "Assessment",
  offered: "Offered",
  hired: "Hired",
  rejected: "Rejected",
};

const FUNNEL_ORDER = ["applied", "screening", "shortlisted", "interview", "assessment", "offered", "hired"];

export function HiringFunnel({ jobStats, isLoading }: HiringFunnelProps) {
  if (isLoading) {
    return (
      <Card className="col-span-1 lg:col-span-2">
        <CardHeader>
          <Skeleton className="h-5 w-36 mb-1" />
          <Skeleton className="h-4 w-56" />
        </CardHeader>
        <CardContent className="space-y-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="space-y-2">
              <div className="flex justify-between">
                <Skeleton className="h-4 w-24" />
                <Skeleton className="h-4 w-12" />
              </div>
              <Skeleton className="h-3 w-full rounded-full" />
            </div>
          ))}
        </CardContent>
      </Card>
    );
  }

  // Build live funnel from backend job stats.
  // jobs_by_status gives us application counts by status key.
  const statusCounts = jobStats?.jobs_by_status ?? {};
  const totalApplications = jobStats?.total_applications ?? 0;

  let funnelStages: StageData[];

  if (totalApplications > 0 && Object.keys(statusCounts).length > 0) {
    // Build from live data
    funnelStages = FUNNEL_ORDER.filter((s) => (statusCounts[s] ?? 0) > 0).map((status) => {
      const count = statusCounts[status] ?? 0;
      const pct = totalApplications > 0 ? (count / totalApplications) * 100 : 0;
      return {
        stage: STATUS_LABELS[status] || status,
        count,
        color: STATUS_COLORS[status] || "bg-primary",
        percentage: Math.round(pct * 10) / 10,
      };
    });

    if (funnelStages.length === 0) {
      funnelStages = [{ stage: "Applied", count: totalApplications, color: "bg-blue-500", percentage: 100 }];
    }
  } else {
    // Graceful fallback placeholder
    funnelStages = [
      { stage: "Applied", count: 0, color: "bg-blue-500", percentage: 100 },
      { stage: "Screened", count: 0, color: "bg-indigo-500", percentage: 62 },
      { stage: "Shortlisted", count: 0, color: "bg-violet-500", percentage: 31 },
      { stage: "Interviewed", count: 0, color: "bg-purple-500", percentage: 15 },
      { stage: "Offered / Hired", count: 0, color: "bg-emerald-500", percentage: 5 },
    ];
  }

  const maxCount = Math.max(...funnelStages.map((s) => s.count), 1);

  return (
    <Card className="col-span-1 lg:col-span-2">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <div>
          <CardTitle className="text-base font-semibold">Hiring Funnel</CardTitle>
          <CardDescription className="text-xs text-muted-foreground">
            {totalApplications > 0
              ? `${totalApplications} total applications across recruitment stages`
              : "Candidate progression across active recruitment stages"}
          </CardDescription>
        </div>
        <Filter className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent className="pt-4 space-y-4">
        {funnelStages.map((stage) => (
          <div key={stage.stage} className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-foreground">{stage.stage}</span>
              <span className="text-muted-foreground tabular-nums">
                <span className="font-semibold text-foreground">{stage.count}</span>{" "}
                {totalApplications > 0 && `(${((stage.count / totalApplications) * 100).toFixed(1)}%)`}
              </span>
            </div>
            <div className="h-2.5 w-full bg-secondary rounded-full overflow-hidden">
              <div
                className={`h-full ${stage.color} rounded-full transition-all duration-700`}
                style={{
                  width: totalApplications > 0
                    ? `${(stage.count / maxCount) * 100}%`
                    : `${stage.percentage}%`,
                }}
              />
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
