"use client";

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { CandidateStatsResponse } from "@/types/candidate";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell, PieChart, Pie } from "recharts";
import { Sparkles, GraduationCap } from "lucide-react";

interface CandidateStatsPanelProps {
  candidateStats?: CandidateStatsResponse;
  isLoading?: boolean;
}

const COLORS = ["#3b82f6", "#8b5cf6", "#ec4899", "#10b981", "#f59e0b", "#6366f1"];

export function CandidateStatsPanel({ candidateStats, isLoading }: CandidateStatsPanelProps) {
  if (isLoading) {
    return (
      <div className="grid gap-4 grid-cols-1 md:grid-cols-2 col-span-1 lg:col-span-3">
        <Card>
          <CardHeader><Skeleton className="h-5 w-32" /></CardHeader>
          <CardContent className="h-64 flex items-center justify-center">
            <Skeleton className="h-48 w-full" />
          </CardContent>
        </Card>
        <Card>
          <CardHeader><Skeleton className="h-5 w-32" /></CardHeader>
          <CardContent className="h-64 flex items-center justify-center">
            <Skeleton className="h-48 w-full" />
          </CardContent>
        </Card>
      </div>
    );
  }

  const topSkillsData = candidateStats?.top_skills?.slice(0, 6) || [
    { skill: "Python", count: 42 },
    { skill: "React", count: 35 },
    { skill: "TypeScript", count: 28 },
    { skill: "Node.js", count: 22 },
    { skill: "FastAPI", count: 18 },
    { skill: "Docker", count: 15 },
  ];

  const eduDistribution = candidateStats?.education_distribution
    ? Object.entries(candidateStats.education_distribution).map(([name, value]) => ({ name, value }))
    : [
        { name: "Bachelor's", value: 65 },
        { name: "Master's", value: 25 },
        { name: "PhD", value: 5 },
        { name: "Other", value: 5 },
      ];

  return (
    <div className="grid gap-4 grid-cols-1 md:grid-cols-2 col-span-1 lg:col-span-3">
      {/* Top Skills Chart */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between pb-2">
          <div>
            <CardTitle className="text-base font-semibold">Top Candidate Skills</CardTitle>
            <CardDescription className="text-xs">Most frequent skills extracted by AI</CardDescription>
          </div>
          <Sparkles className="h-4 w-4 text-violet-500" />
        </CardHeader>
        <CardContent className="pt-2">
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topSkillsData} layout="vertical" margin={{ top: 5, right: 20, left: 20, bottom: 5 }}>
                <XAxis type="number" hide />
                <YAxis dataKey="skill" type="category" tick={{ fontSize: 12 }} width={80} />
                <Tooltip
                  // eslint-disable-next-line @typescript-eslint/no-explicit-any
                  formatter={(val: any) => [`${val} candidates`, "Count"]}
                  contentStyle={{ backgroundColor: "var(--background)", borderRadius: "8px", borderColor: "var(--border)" }}
                />
                <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                  {topSkillsData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      {/* Education Distribution */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between pb-2">
          <div>
            <CardTitle className="text-base font-semibold">Education Breakdown</CardTitle>
            <CardDescription className="text-xs">Distribution by highest degree achieved</CardDescription>
          </div>
          <GraduationCap className="h-4 w-4 text-sky-500" />
        </CardHeader>
        <CardContent className="pt-2 flex items-center justify-center">
          <div className="h-56 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={eduDistribution}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={75}
                  paddingAngle={5}
                  dataKey="value"
                  label={({ name, percent }: { name?: string; percent?: number }) => `${name || ''} (${((percent || 0) * 100).toFixed(0)}%)`}
                  labelLine={false}
                >
                  {eduDistribution.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "var(--background)", borderRadius: "8px", borderColor: "var(--border)" }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
