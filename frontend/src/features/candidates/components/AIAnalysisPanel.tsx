"use client";

import type { AgentResponse } from "@/types/candidate";
import { ScoreCard } from "./ScoreCard";
import { FileSearch, Target, Building2, ShieldAlert, MessageSquare } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface AIAnalysisPanelProps {
  resumeAnalysis?: AgentResponse | null;
  skillGap?: AgentResponse | null;
  companyFit?: AgentResponse | null;
  hiringRisk?: AgentResponse | null;
  interviewQuestions?: AgentResponse | null;
  decision?: {
    decision: string;
    score: number;
    confidence: number;
    explanation: string;
    evidence: string[];
    recommendations: string[];
  } | null;
  isLoading?: boolean;
}

function getDecisionBadge(decision: string) {
  switch (decision) {
    case "Strong Hire":
      return "bg-emerald-500/10 text-emerald-600 border-emerald-500/30";
    case "Hire":
      return "bg-blue-500/10 text-blue-600 border-blue-500/30";
    case "Borderline":
      return "bg-amber-500/10 text-amber-600 border-amber-500/30";
    case "Reject":
      return "bg-red-500/10 text-red-600 border-red-500/30";
    default:
      return "bg-muted text-muted-foreground border-border";
  }
}

export function AIAnalysisPanel({
  resumeAnalysis,
  skillGap,
  companyFit,
  hiringRisk,
  interviewQuestions,
  decision,
  isLoading,
}: AIAnalysisPanelProps) {
  return (
    <div className="space-y-6">
      {/* Decision Banner */}
      {decision && (
        <Card className="border-2">
          <CardHeader>
            <CardTitle className="text-lg">Hiring Recommendation</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4">
              <span
                className={`inline-flex items-center rounded-full border px-4 py-1.5 text-sm font-semibold ${getDecisionBadge(decision.decision)}`}
              >
                {decision.decision}
              </span>
              <span className="text-2xl font-bold tabular-nums">
                {decision.score.toFixed(1)} <span className="text-sm text-muted-foreground font-normal">/ 10</span>
              </span>
            </div>
            <p className="text-sm text-muted-foreground leading-relaxed">{decision.explanation}</p>
            {decision.recommendations.length > 0 && (
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
                  Next Steps
                </p>
                <ul className="list-disc list-inside text-sm space-y-1">
                  {decision.recommendations.map((rec, i) => (
                    <li key={i} className="text-muted-foreground">{rec}</li>
                  ))}
                </ul>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Score Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <ScoreCard
          title="Resume Analysis"
          icon={<FileSearch className="h-4 w-4 text-muted-foreground" />}
          data={resumeAnalysis}
          isLoading={isLoading}
          accentColor="bg-blue-500"
        />
        <ScoreCard
          title="Skill Gap"
          icon={<Target className="h-4 w-4 text-muted-foreground" />}
          data={skillGap}
          isLoading={isLoading}
          accentColor="bg-violet-500"
        />
        <ScoreCard
          title="Company Fit"
          icon={<Building2 className="h-4 w-4 text-muted-foreground" />}
          data={companyFit}
          isLoading={isLoading}
          accentColor="bg-pink-500"
        />
        <ScoreCard
          title="Hiring Risk"
          icon={<ShieldAlert className="h-4 w-4 text-muted-foreground" />}
          data={hiringRisk}
          isLoading={isLoading}
          accentColor="bg-amber-500"
        />
        <ScoreCard
          title="Interview Questions"
          icon={<MessageSquare className="h-4 w-4 text-muted-foreground" />}
          data={interviewQuestions}
          isLoading={isLoading}
          accentColor="bg-emerald-500"
        />
      </div>
    </div>
  );
}
