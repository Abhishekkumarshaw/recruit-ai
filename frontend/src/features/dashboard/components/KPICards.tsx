"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Users,
  Briefcase,
  FileText,
  TrendingUp,
  CheckCircle,
  Clock,
  type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";
import type { CandidateStatsResponse } from "@/types/candidate";
import type { JobStatsResponse } from "@/types/job";

interface KPICardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: { value: number; label: string };
  accentColor: string;
  iconBg: string;
}

function KPICard({ title, value, subtitle, icon: Icon, trend, accentColor, iconBg }: KPICardProps) {
  return (
    <Card className="relative overflow-hidden group hover:shadow-lg transition-all duration-300 hover:-translate-y-0.5">
      <div className={cn("absolute top-0 left-0 h-1 w-full", accentColor)} />
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">{title}</CardTitle>
        <div className={cn("h-9 w-9 rounded-lg flex items-center justify-center", iconBg)}>
          <Icon className="h-4 w-4 text-white" />
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-3xl font-bold tabular-nums tracking-tight">{value}</div>
        {subtitle && (
          <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>
        )}
        {trend && (
          <div className="flex items-center gap-1 mt-2">
            <TrendingUp className={cn("h-3 w-3", trend.value >= 0 ? "text-emerald-500" : "text-red-500")} />
            <span className={cn("text-xs font-medium", trend.value >= 0 ? "text-emerald-500" : "text-red-500")}>
              {trend.value >= 0 ? "+" : ""}{trend.value}%
            </span>
            <span className="text-xs text-muted-foreground">{trend.label}</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function KPICardSkeleton() {
  return (
    <Card className="relative overflow-hidden">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <Skeleton className="h-4 w-24" />
        <Skeleton className="h-9 w-9 rounded-lg" />
      </CardHeader>
      <CardContent>
        <Skeleton className="h-8 w-20 mb-1" />
        <Skeleton className="h-3 w-32" />
      </CardContent>
    </Card>
  );
}

interface KPICardsProps {
  candidateStats?: CandidateStatsResponse;
  jobStats?: JobStatsResponse;
  isLoading: boolean;
}

export function KPICards({ candidateStats, jobStats, isLoading }: KPICardsProps) {
  if (isLoading) {
    return (
      <div className="grid gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {Array.from({ length: 6 }).map((_, i) => (
          <KPICardSkeleton key={i} />
        ))}
      </div>
    );
  }

  const cards: KPICardProps[] = [
    {
      title: "Total Candidates",
      value: candidateStats?.total_candidates ?? 0,
      subtitle: `${candidateStats?.parsed_candidates ?? 0} parsed`,
      icon: Users,
      accentColor: "bg-blue-500",
      iconBg: "bg-blue-500",
    },
    {
      title: "Active Jobs",
      value: jobStats?.active_jobs ?? 0,
      subtitle: `${jobStats?.total_jobs ?? 0} total jobs`,
      icon: Briefcase,
      accentColor: "bg-violet-500",
      iconBg: "bg-violet-500",
    },
    {
      title: "Applications",
      value: jobStats?.total_applications ?? 0,
      subtitle: `${jobStats?.avg_applications_per_job ?? 0} avg per job`,
      icon: FileText,
      accentColor: "bg-emerald-500",
      iconBg: "bg-emerald-500",
    },
    {
      title: "Parse Rate",
      value: candidateStats && candidateStats.total_candidates > 0
        ? `${Math.round((candidateStats.parsed_candidates / candidateStats.total_candidates) * 100)}%`
        : "—",
      subtitle: "Resume parse success",
      icon: CheckCircle,
      accentColor: "bg-amber-500",
      iconBg: "bg-amber-500",
    },
    {
      title: "Avg Experience",
      value: candidateStats?.avg_experience_years
        ? `${candidateStats.avg_experience_years.toFixed(1)} yrs`
        : "—",
      subtitle: "Across all candidates",
      icon: TrendingUp,
      accentColor: "bg-pink-500",
      iconBg: "bg-pink-500",
    },
    {
      title: "Avg per Job",
      value: jobStats?.avg_applications_per_job?.toFixed(1) ?? "—",
      subtitle: "Applications per opening",
      icon: Clock,
      accentColor: "bg-cyan-500",
      iconBg: "bg-cyan-500",
    },
  ];

  return (
    <div className="grid gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
      {cards.map((card) => (
        <KPICard key={card.title} {...card} />
      ))}
    </div>
  );
}
