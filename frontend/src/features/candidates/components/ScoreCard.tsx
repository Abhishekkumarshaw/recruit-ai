"use client";

import type { AgentResponse } from "@/types/candidate";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface ScoreCardProps {
  title: string;
  icon?: React.ReactNode;
  data?: AgentResponse | null;
  isLoading?: boolean;
  accentColor?: string;
}

function getScoreColor(score: number) {
  if (score >= 8) return "text-emerald-500";
  if (score >= 6) return "text-amber-500";
  if (score >= 4) return "text-orange-500";
  return "text-red-500";
}

function getConfidenceLabel(confidence: number) {
  if (confidence >= 0.8) return "High";
  if (confidence >= 0.5) return "Medium";
  return "Low";
}

function getConfidenceColor(confidence: number) {
  if (confidence >= 0.8) return "bg-emerald-500";
  if (confidence >= 0.5) return "bg-amber-500";
  return "bg-red-500";
}

export function ScoreCard({ title, icon, data, isLoading, accentColor }: ScoreCardProps) {
  if (isLoading) {
    return (
      <Card className="relative overflow-hidden">
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">{title}</CardTitle>
          {icon}
        </CardHeader>
        <CardContent>
          <div className="animate-pulse space-y-3">
            <div className="h-8 w-20 bg-muted rounded" />
            <div className="h-3 w-full bg-muted rounded" />
            <div className="h-3 w-3/4 bg-muted rounded" />
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!data) {
    return (
      <Card className="relative overflow-hidden opacity-60">
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">{title}</CardTitle>
          {icon}
        </CardHeader>
        <CardContent>
          <p className="text-xs text-muted-foreground">No analysis available</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="relative overflow-hidden group hover:shadow-lg transition-shadow duration-300">
      {accentColor && (
        <div className={cn("absolute top-0 left-0 h-1 w-full", accentColor)} />
      )}
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        {icon}
      </CardHeader>
      <CardContent className="space-y-3">
        {/* Score */}
        <div className="flex items-baseline gap-2">
          <span className={cn("text-3xl font-bold tabular-nums", getScoreColor(data.score))}>
            {data.score.toFixed(1)}
          </span>
          <span className="text-sm text-muted-foreground">/ 10</span>
        </div>

        {/* Confidence indicator */}
        <div className="flex items-center gap-2">
          <div className="flex-1 h-1.5 rounded-full bg-muted overflow-hidden">
            <div
              className={cn("h-full rounded-full transition-all duration-500", getConfidenceColor(data.confidence))}
              style={{ width: `${data.confidence * 100}%` }}
            />
          </div>
          <span className="text-xs text-muted-foreground whitespace-nowrap">
            {getConfidenceLabel(data.confidence)} ({(data.confidence * 100).toFixed(0)}%)
          </span>
        </div>

        {/* Explanation */}
        <p className="text-xs text-muted-foreground line-clamp-3 leading-relaxed">
          {data.explanation}
        </p>
      </CardContent>
    </Card>
  );
}
