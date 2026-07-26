"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Sparkles, ArrowRight } from "lucide-react";

export function CTASection() {
  return (
    <section className="py-20 md:py-28 relative overflow-hidden">
      <div className="container max-w-5xl mx-auto px-4 sm:px-8 text-center space-y-8 relative z-10">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border bg-secondary text-xs font-medium text-muted-foreground">
          <Sparkles className="h-3.5 w-3.5 text-violet-500" />
          <span>Transform Your Talent Acquisition Today</span>
        </div>
        <h2 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-foreground">
          Ready to Automate Your Candidate Pipeline?
        </h2>
        <p className="text-muted-foreground text-lg max-w-xl mx-auto">
          Join leading enterprises hiring top candidates with RecruitAI&apos;s multi-agent evaluation platform.
        </p>
        <div className="flex flex-col sm:flex-row justify-center items-center gap-4 pt-4">
          <Link href="/register">
            <Button size="lg" className="h-12 px-8 text-base shadow-lg shadow-primary/25 rounded-xl group w-full sm:w-auto">
              Get Started for Free
              <ArrowRight className="ml-2 h-4 w-4 transition-transform group-hover:translate-x-1" />
            </Button>
          </Link>
          <Link href="/dashboard">
            <Button variant="outline" size="lg" className="h-12 px-8 text-base rounded-xl w-full sm:w-auto">
              Explore Live Demo
            </Button>
          </Link>
        </div>
      </div>
    </section>
  );
}
