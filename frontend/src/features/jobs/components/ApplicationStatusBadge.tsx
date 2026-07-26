"use client";

import { Badge } from "@/components/ui/badge";
import { ApplicationStatus } from "@/types/job";
import { cn } from "@/lib/utils";

interface ApplicationStatusBadgeProps {
  status: ApplicationStatus | string;
  className?: string;
}

export function ApplicationStatusBadge({ status, className }: ApplicationStatusBadgeProps) {
  switch (status) {
    case ApplicationStatus.APPLIED:
      return <Badge className={cn("bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/20", className)}>Applied</Badge>;
    case ApplicationStatus.SCREENING:
      return <Badge className={cn("bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 border-indigo-500/20", className)}>Screening</Badge>;
    case ApplicationStatus.SHORTLISTED:
      return <Badge className={cn("bg-violet-500/10 text-violet-600 dark:text-violet-400 border-violet-500/20", className)}>Shortlisted</Badge>;
    case ApplicationStatus.INTERVIEW:
      return <Badge className={cn("bg-purple-500/10 text-purple-600 dark:text-purple-400 border-purple-500/20", className)}>Interview</Badge>;
    case ApplicationStatus.ASSESSMENT:
      return <Badge className={cn("bg-cyan-500/10 text-cyan-600 dark:text-cyan-400 border-cyan-500/20", className)}>Assessment</Badge>;
    case ApplicationStatus.OFFERED:
      return <Badge className={cn("bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20", className)}>Offered</Badge>;
    case ApplicationStatus.HIRED:
      return <Badge className={cn("bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20", className)}>Hired</Badge>;
    case ApplicationStatus.REJECTED:
      return <Badge className={cn("bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/20", className)}>Rejected</Badge>;
    case ApplicationStatus.WITHDRAWN:
      return <Badge className={cn("bg-muted text-muted-foreground", className)}>Withdrawn</Badge>;
    default:
      return <Badge variant="outline" className={className}>{status}</Badge>;
  }
}
