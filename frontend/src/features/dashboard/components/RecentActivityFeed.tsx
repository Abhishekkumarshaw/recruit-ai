"use client";

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Activity, UserPlus, Briefcase, FileSearch, CheckCircle2 } from "lucide-react";
import type { CandidateSummaryResponse } from "@/types/candidate";
import type { JobSummaryResponse } from "@/types/job";

interface RecentActivityFeedProps {
  recentCandidates?: CandidateSummaryResponse[];
  recentJobs?: JobSummaryResponse[];
  isLoading?: boolean;
}

interface ActivityItem {
  id: string;
  type: "candidate" | "job" | "analysis" | "status";
  title: string;
  description: string;
  time: string;
}

function timeAgo(isoString: string): string {
  const now = Date.now();
  const then = new Date(isoString).getTime();
  const diffMs = now - then;
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 1) return "just now";
  if (diffMins < 60) return `${diffMins} min${diffMins !== 1 ? "s" : ""} ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours} hr${diffHours !== 1 ? "s" : ""} ago`;
  const diffDays = Math.floor(diffHours / 24);
  return `${diffDays} day${diffDays !== 1 ? "s" : ""} ago`;
}

export function RecentActivityFeed({
  recentCandidates,
  recentJobs,
  isLoading,
}: RecentActivityFeedProps) {
  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <Skeleton className="h-5 w-36 mb-1" />
          <Skeleton className="h-4 w-56" />
        </CardHeader>
        <CardContent className="space-y-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="flex items-start gap-3">
              <Skeleton className="h-8 w-8 rounded-full shrink-0" />
              <div className="flex-1 space-y-1.5">
                <Skeleton className="h-3.5 w-48" />
                <Skeleton className="h-3 w-64" />
              </div>
              <Skeleton className="h-3 w-16 shrink-0" />
            </div>
          ))}
        </CardContent>
      </Card>
    );
  }

  // Build live activity items from real data
  const activities: ActivityItem[] = [];

  // Recent candidates → uploads
  (recentCandidates || []).slice(0, 3).forEach((c, i) => {
    activities.push({
      id: `c-${i}`,
      type: "candidate",
      title: c.is_parsed ? "Resume parsed & NLP extracted" : "New candidate resume uploaded",
      description: c.name
        ? `${c.name} — ${c.skills.slice(0, 3).join(", ") || "skills being extracted"}`
        : `Candidate profile created — ${c.skills.length} skills found`,
      time: timeAgo(c.created_at),
    });
  });

  // Recent jobs → published
  (recentJobs || []).slice(0, 3).forEach((j, i) => {
    activities.push({
      id: `j-${i}`,
      type: "job",
      title: `Job opening: ${j.title}`,
      description: `${j.department || "General"} • ${j.work_mode} • ${j.application_count} applicant${j.application_count !== 1 ? "s" : ""}`,
      time: timeAgo(j.created_at),
    });
  });



  // If no live data yet, show informational empty state
  const displayItems = activities.length > 0
    ? activities
    : [
        {
          id: "empty-1",
          type: "candidate" as const,
          title: "No recent activity yet",
          description: "Upload a resume or create a job opening to see live activity here.",
          time: "now",
        },
      ];

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <div>
          <CardTitle className="text-base font-semibold">Recent Activity</CardTitle>
          <CardDescription className="text-xs">
            Live stream of recruitment actions & AI events
          </CardDescription>
        </div>
        <Activity className="h-4 w-4 text-violet-500" />
      </CardHeader>
      <CardContent className="pt-4">
        <div className="space-y-4">
          {displayItems.map((item) => (
            <div key={item.id} className="flex items-start gap-3 text-xs">
              <div className="mt-0.5 rounded-full p-1.5 bg-secondary text-foreground shrink-0">
                {item.type === "candidate" && <UserPlus className="h-3.5 w-3.5 text-blue-500" />}
                {item.type === "analysis" && <FileSearch className="h-3.5 w-3.5 text-violet-500" />}
                {item.type === "job" && <Briefcase className="h-3.5 w-3.5 text-emerald-500" />}
                {item.type === "status" && <CheckCircle2 className="h-3.5 w-3.5 text-amber-500" />}
              </div>
              <div className="flex-1 space-y-0.5 min-w-0">
                <p className="font-medium text-foreground truncate">{item.title}</p>
                <p className="text-muted-foreground truncate">{item.description}</p>
              </div>
              <span className="text-[10px] text-muted-foreground whitespace-nowrap shrink-0">
                {item.time}
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
