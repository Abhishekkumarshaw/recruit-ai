"use client";

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { JobStatsResponse } from "@/types/job";
import { Building2 } from "lucide-react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from "recharts";

interface JobStatsPanelProps {
  jobStats?: JobStatsResponse;
  isLoading?: boolean;
}

const DEPT_COLORS = ["#0284c7", "#0d9488", "#059669", "#7c3aed", "#c026d3"];

export function JobStatsPanel({ jobStats, isLoading }: JobStatsPanelProps) {
  if (isLoading) {
    return (
      <Card className="col-span-1 lg:col-span-2">
        <CardHeader><Skeleton className="h-5 w-40" /></CardHeader>
        <CardContent className="h-56 flex items-center justify-center">
          <Skeleton className="h-44 w-full" />
        </CardContent>
      </Card>
    );
  }

  const deptData = jobStats?.jobs_by_department
    ? Object.entries(jobStats.jobs_by_department).map(([dept, count]) => ({ dept, count }))
    : [
        { dept: "Engineering", count: 12 },
        { dept: "Product", count: 5 },
        { dept: "Design", count: 4 },
        { dept: "Marketing", count: 3 },
        { dept: "Sales", count: 6 },
      ];

  return (
    <Card className="col-span-1 lg:col-span-2">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <div>
          <CardTitle className="text-base font-semibold">Openings by Department</CardTitle>
          <CardDescription className="text-xs">Active hiring demand across divisions</CardDescription>
        </div>
        <Building2 className="h-4 w-4 text-emerald-500" />
      </CardHeader>
      <CardContent className="pt-2">
        <div className="h-56 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={deptData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <XAxis dataKey="dept" tick={{ fontSize: 12 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip contentStyle={{ backgroundColor: "var(--background)", borderRadius: "8px", borderColor: "var(--border)" }} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {deptData.map((_, index) => (
                  <Cell key={`cell-${index}`} fill={DEPT_COLORS[index % DEPT_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}
