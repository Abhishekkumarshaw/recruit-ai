"use client";

import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Upload, PlusCircle, Search, Sparkles, ArrowRight } from "lucide-react";

interface ActionItem {
  title: string;
  description: string;
  href: string;
  icon: React.ReactNode;
  color: string;
}

const actions: ActionItem[] = [
  {
    title: "Upload Resume",
    description: "Upload & parse candidate resumes with AI",
    href: "/candidates",
    icon: <Upload className="h-5 w-5 text-blue-500" />,
    color: "hover:border-blue-500/50 hover:bg-blue-500/5",
  },
  {
    title: "Create Job Opening",
    description: "Publish a new job description with AI skill extraction",
    href: "/jobs/new",
    icon: <PlusCircle className="h-5 w-5 text-emerald-500" />,
    color: "hover:border-emerald-500/50 hover:bg-emerald-500/5",
  },
  {
    title: "Semantic Candidate Search",
    description: "Search candidates using natural language AI queries",
    href: "/search",
    icon: <Search className="h-5 w-5 text-violet-500" />,
    color: "hover:border-violet-500/50 hover:bg-violet-500/5",
  },
  {
    title: "Run Multi-Agent Audit",
    description: "Trigger full 5-agent evaluation pipeline",
    href: "/candidates",
    icon: <Sparkles className="h-5 w-5 text-amber-500" />,
    color: "hover:border-amber-500/50 hover:bg-amber-500/5",
  },
];

export function QuickActions() {
  return (
    <Card className="col-span-1 lg:col-span-1">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-semibold">Quick Actions</CardTitle>
        <CardDescription className="text-xs">Shortcuts to common recruiting tasks</CardDescription>
      </CardHeader>
      <CardContent className="pt-4 grid grid-cols-1 gap-2.5">
        {actions.map((act) => (
          <Link key={act.title} href={act.href}>
            <div
              className={`p-3 border rounded-lg flex items-center justify-between transition-all duration-200 cursor-pointer ${act.color}`}
            >
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-md bg-secondary">{act.icon}</div>
                <div>
                  <h4 className="text-xs font-semibold text-foreground">{act.title}</h4>
                  <p className="text-[11px] text-muted-foreground line-clamp-1">{act.description}</p>
                </div>
              </div>
              <ArrowRight className="h-4 w-4 text-muted-foreground opacity-50 group-hover:opacity-100" />
            </div>
          </Link>
        ))}
      </CardContent>
    </Card>
  );
}
