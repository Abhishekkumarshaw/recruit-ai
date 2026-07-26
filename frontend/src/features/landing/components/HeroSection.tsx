"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Sparkles, ArrowRight, ShieldCheck, Zap, Award } from "lucide-react";

export function HeroSection() {
  return (
    <section className="relative overflow-hidden pt-20 pb-16 md:pt-32 md:pb-24 border-b">
      {/* Background glow effects */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[350px] bg-gradient-to-tr from-violet-500/20 via-blue-500/20 to-pink-500/20 blur-[120px] rounded-full pointer-events-none" />

      <div className="container max-w-6xl mx-auto px-4 sm:px-8 relative z-10 text-center space-y-8">
        {/* Badge */}
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border bg-secondary/80 text-xs font-medium text-muted-foreground backdrop-blur-sm shadow-sm">
          <Sparkles className="h-3.5 w-3.5 text-violet-500 animate-pulse" />
          <span>Next-Generation Autonomous Talent Acquisition</span>
        </div>

        {/* Headline */}
        <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-foreground max-w-4xl mx-auto leading-[1.1]">
          Hire 10x Faster with <br className="hidden sm:inline" />
          <span className="bg-gradient-to-r from-violet-600 via-blue-600 to-cyan-500 bg-clip-text text-transparent">
            Multi-Agent AI Intelligence
          </span>
        </h1>

        {/* Subtitle */}
        <p className="text-lg sm:text-xl text-muted-foreground max-w-2xl mx-auto font-normal leading-relaxed">
          RecruitAI deploys specialized AI agents to instantly parse resumes, match candidates semantically, conduct skill gap audits, and generate personalized interview guides.
        </p>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <Link href="/register">
            <Button size="lg" className="h-12 px-8 text-base shadow-lg shadow-primary/25 rounded-xl group w-full sm:w-auto">
              Start Free Trial
              <ArrowRight className="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
            </Button>
          </Link>
          <Link href="/login">
            <Button variant="outline" size="lg" className="h-12 px-8 text-base rounded-xl w-full sm:w-auto">
              Request Live Demo
            </Button>
          </Link>
        </div>

        {/* Trust Badges */}
        <div className="pt-12 flex flex-wrap items-center justify-center gap-8 text-xs text-muted-foreground font-medium">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-emerald-500" /> SOC2 Type II Certified
          </div>
          <div className="flex items-center gap-2">
            <Zap className="h-4 w-4 text-amber-500" /> Sub-Second Resume Parsing
          </div>
          <div className="flex items-center gap-2">
            <Award className="h-4 w-4 text-blue-500" /> 95%+ Matching Precision
          </div>
        </div>
      </div>
    </section>
  );
}
