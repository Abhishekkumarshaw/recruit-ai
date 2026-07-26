"use client";

import type { TimelineEvent } from "@/types/candidate";
import { FileText, Brain, Calendar, CheckCircle, Upload } from "lucide-react";
import { cn } from "@/lib/utils";

const iconMap: Record<TimelineEvent["type"], React.ReactNode> = {
  resume_uploaded: <Upload className="h-4 w-4" />,
  resume_parsed: <FileText className="h-4 w-4" />,
  ai_analysis: <Brain className="h-4 w-4" />,
  interview_scheduled: <Calendar className="h-4 w-4" />,
  hiring_decision: <CheckCircle className="h-4 w-4" />,
};

const colorMap: Record<TimelineEvent["type"], string> = {
  resume_uploaded: "bg-blue-500",
  resume_parsed: "bg-violet-500",
  ai_analysis: "bg-amber-500",
  interview_scheduled: "bg-pink-500",
  hiring_decision: "bg-emerald-500",
};

interface CandidateTimelineProps {
  events: TimelineEvent[];
}

export function CandidateTimeline({ events }: CandidateTimelineProps) {
  if (!events.length) {
    return (
      <p className="text-sm text-muted-foreground text-center py-8">
        No timeline events yet.
      </p>
    );
  }

  return (
    <div className="relative space-y-0">
      {/* Vertical line */}
      <div className="absolute left-4 top-2 bottom-2 w-0.5 bg-border" />

      {events.map((event) => (
        <div key={event.id} className="relative flex gap-4 pb-8 last:pb-0">
          {/* Dot */}
          <div
            className={cn(
              "relative z-10 flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-white shadow-md",
              colorMap[event.type]
            )}
          >
            {iconMap[event.type]}
          </div>

          {/* Content */}
          <div className="flex-1 pt-0.5">
            <p className="text-sm font-medium leading-none">{event.title}</p>
            <p className="mt-1 text-xs text-muted-foreground">{event.description}</p>
            <p className="mt-2 text-xs text-muted-foreground/70">
              {new Date(event.timestamp).toLocaleString()}
            </p>
          </div>
        </div>
      ))}
    </div>
  );
}
