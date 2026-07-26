"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { FileText, Cpu, Search, HelpCircle, ShieldAlert, Sparkles } from "lucide-react";

interface Feature {
  icon: React.ReactNode;
  title: string;
  description: string;
  badge: string;
}

const features: Feature[] = [
  {
    icon: <FileText className="h-6 w-6 text-blue-500" />,
    title: "Instant Resume Parser",
    description: "Deep NLP parsing extracts structured work history, education, skills, and certifications from PDF/DOCX in milliseconds.",
    badge: "NLP Pipeline",
  },
  {
    icon: <Search className="h-6 w-6 text-violet-500" />,
    title: "Vector Semantic Search",
    description: "Search candidates using natural language like 'senior python engineer with microservices experience' powered by pgvector.",
    badge: "Vector Embeddings",
  },
  {
    icon: <Cpu className="h-6 w-6 text-emerald-500" />,
    title: "Skill Gap Auditor",
    description: "AI agent identifies missing core competencies, evaluates transferable experience, and computes exact match percentages.",
    badge: "Agent System",
  },
  {
    icon: <HelpCircle className="h-6 w-6 text-amber-500" />,
    title: "Interview Architect",
    description: "Generates custom behavioral and technical interview questions tailored specifically to probe the candidate's resume gaps.",
    badge: "Autonomous",
  },
  {
    icon: <ShieldAlert className="h-6 w-6 text-rose-500" />,
    title: "Hiring Risk Evaluation",
    description: "Detects job hopping patterns, employment gap anomalies, and tenure inconsistencies to mitigate costly mis-hires.",
    badge: "Risk AI",
  },
  {
    icon: <Sparkles className="h-6 w-6 text-cyan-500" />,
    title: "Culture & Company Fit",
    description: "Evaluates candidate work environment preferences against company culture metrics for long-term retention.",
    badge: "Psychology AI",
  },
];

export function FeaturesGrid() {
  return (
    <section id="features" className="py-20 md:py-28 bg-secondary/30 border-b">
      <div className="container max-w-7xl mx-auto px-4 sm:px-8 space-y-12">
        <div className="text-center space-y-4 max-w-2xl mx-auto">
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight text-foreground">
            Enterprise AI Recruitment Suite
          </h2>
          <p className="text-muted-foreground text-base">
            Replace manual resume screening with autonomous multi-agent intelligence built for modern hiring teams.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feat) => (
            <Card key={feat.title} className="relative overflow-hidden group hover:shadow-xl transition-all duration-300 hover:-translate-y-1 border-border/80">
              <CardHeader className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="p-3 rounded-xl bg-background border shadow-sm group-hover:scale-110 transition-transform">
                    {feat.icon}
                  </div>
                  <span className="text-[10px] font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-secondary text-muted-foreground">
                    {feat.badge}
                  </span>
                </div>
                <CardTitle className="text-xl font-bold">{feat.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground leading-relaxed">{feat.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}
