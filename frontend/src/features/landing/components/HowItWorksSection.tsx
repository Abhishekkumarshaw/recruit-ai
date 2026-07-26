"use client";

import { UploadCloud, Bot, CheckCircle2 } from "lucide-react";

interface Step {
  number: string;
  icon: React.ReactNode;
  title: string;
  description: string;
}

const steps: Step[] = [
  {
    number: "01",
    icon: <UploadCloud className="h-7 w-7 text-blue-500" />,
    title: "Ingest Resumes & JDs",
    description: "Drag & drop candidate resumes or connect your existing ATS. AI automatically cleanses and formats all unstructured document data.",
  },
  {
    number: "02",
    icon: <Bot className="h-7 w-7 text-violet-500" />,
    title: "Orchestrate AI Agents",
    description: "5 specialized AI agents run parallel audits assessing technical skills, cultural fit, interview questions, and hiring risk score.",
  },
  {
    number: "03",
    icon: <CheckCircle2 className="h-7 w-7 text-emerald-500" />,
    title: "Make Confident Hires",
    description: "Review composite match scores, candidate rankings, and automated interview kits to hire top 1% talent in days, not weeks.",
  },
];

export function HowItWorksSection() {
  return (
    <section id="how-it-works" className="py-20 md:py-28 border-b">
      <div className="container max-w-7xl mx-auto px-4 sm:px-8 space-y-16">
        <div className="text-center space-y-4 max-w-2xl mx-auto">
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight text-foreground">
            How RecruitAI Operates
          </h2>
          <p className="text-muted-foreground text-base">
            From raw resume to data-backed hiring decision in three effortless steps.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
          {steps.map((step) => (
            <div key={step.number} className="relative space-y-4 p-6 rounded-2xl border bg-card hover:shadow-lg transition-shadow">
              <div className="flex items-center justify-between">
                <div className="p-3 rounded-xl bg-secondary">{step.icon}</div>
                <span className="text-3xl font-extrabold text-muted-foreground/30">{step.number}</span>
              </div>
              <h3 className="text-xl font-bold text-foreground pt-2">{step.title}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{step.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
