"use client";

import { Badge } from "@/components/ui/badge";
import { JobStatus } from "@/types/job";
import { cn } from "@/lib/utils";

interface JobStatusBadgeProps {
  status: JobStatus | string;
  className?: string;
}

export function JobStatusBadge({ status, className }: JobStatusBadgeProps) {
  switch (status) {
    case JobStatus.ACTIVE:
      return <Badge className={cn("bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 hover:bg-emerald-500/20 border-emerald-500/20 font-medium", className)}>Active</Badge>;
    case JobStatus.DRAFT:
      return <Badge className={cn("bg-zinc-500/10 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-500/20 border-zinc-500/20 font-medium", className)}>Draft</Badge>;
    case JobStatus.PAUSED:
      return <Badge className={cn("bg-amber-500/10 text-amber-600 dark:text-amber-400 hover:bg-amber-500/20 border-amber-500/20 font-medium", className)}>Paused</Badge>;
    case JobStatus.CLOSED:
      return <Badge className={cn("bg-rose-500/10 text-rose-600 dark:text-rose-400 hover:bg-rose-500/20 border-rose-500/20 font-medium", className)}>Closed</Badge>;
    case JobStatus.ARCHIVED:
      return <Badge className={cn("bg-muted text-muted-foreground hover:bg-muted/80 font-medium", className)}>Archived</Badge>;
    default:
      return <Badge variant="outline" className={className}>{status}</Badge>;
  }
}
