"use client";

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Cpu, Bot, Zap, ShieldCheck } from "lucide-react";
import { Progress } from "@/components/ui/progress";

export function AIUsagePanel() {
  return (
    <Card className="col-span-1 lg:col-span-1">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <div>
          <CardTitle className="text-base font-semibold">AI Agent Metrics</CardTitle>
          <CardDescription className="text-xs">Quota & multi-agent system status</CardDescription>
        </div>
        <Cpu className="h-4 w-4 text-cyan-500" />
      </CardHeader>
      <CardContent className="pt-4 space-y-5">
        {/* Token Quota */}
        <div className="space-y-2">
          <div className="flex justify-between text-xs">
            <span className="font-medium flex items-center gap-1.5">
              <Zap className="h-3.5 w-3.5 text-amber-500" /> Monthly Token Usage
            </span>
            <span className="text-muted-foreground font-semibold">68,420 / 100,000</span>
          </div>
          <Progress value={68.4} className="h-2" />
        </div>

        {/* Agents Active */}
        <div className="grid grid-cols-2 gap-3 pt-1">
          <div className="p-3 bg-secondary/50 rounded-lg space-y-1">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Bot className="h-3.5 w-3.5 text-violet-500" /> Active Agents
            </div>
            <p className="text-xl font-bold text-foreground">5 / 5</p>
          </div>
          <div className="p-3 bg-secondary/50 rounded-lg space-y-1">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-500" /> AI Confidence
            </div>
            <p className="text-xl font-bold text-foreground">94.2%</p>
          </div>
        </div>

        {/* Agent Badges */}
        <div className="space-y-2 text-xs">
          <p className="font-medium text-muted-foreground">Deployed Agents:</p>
          <div className="flex flex-wrap gap-1.5">
            <span className="px-2 py-0.5 rounded bg-blue-500/10 text-blue-600 dark:text-blue-400 font-medium">Resume Parser</span>
            <span className="px-2 py-0.5 rounded bg-violet-500/10 text-violet-600 dark:text-violet-400 font-medium">Skill Gap</span>
            <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-medium">Company Fit</span>
            <span className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-600 dark:text-amber-400 font-medium">Interview Gen</span>
            <span className="px-2 py-0.5 rounded bg-rose-500/10 text-rose-600 dark:text-rose-400 font-medium">Hiring Risk</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
