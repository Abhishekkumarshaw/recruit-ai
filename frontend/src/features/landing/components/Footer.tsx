"use client";

import Link from "next/link";
import { Sparkles } from "lucide-react";

export function Footer() {
  return (
    <footer className="border-t bg-secondary/20 text-muted-foreground py-12 text-sm">
      <div className="container max-w-7xl mx-auto px-4 sm:px-8 grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="space-y-3">
          <Link href="/" className="flex items-center space-x-2">
            <div className="h-7 w-7 bg-primary rounded-lg flex items-center justify-center">
              <Sparkles className="h-4 w-4 text-primary-foreground" />
            </div>
            <span className="font-bold text-lg text-foreground">RecruitAI</span>
          </Link>
          <p className="text-xs text-muted-foreground leading-relaxed">
            Enterprise AI recruitment software with multi-agent candidate parsing, semantic search, and match analytics.
          </p>
        </div>

        <div>
          <h4 className="font-semibold text-foreground mb-3 text-xs uppercase tracking-wider">Product</h4>
          <ul className="space-y-2 text-xs">
            <li><a href="#features" className="hover:text-foreground">Resume Parser</a></li>
            <li><a href="#features" className="hover:text-foreground">Semantic Search</a></li>
            <li><a href="#features" className="hover:text-foreground">Skill Gap Auditor</a></li>
            <li><a href="#features" className="hover:text-foreground">Interview Architect</a></li>
          </ul>
        </div>

        <div>
          <h4 className="font-semibold text-foreground mb-3 text-xs uppercase tracking-wider">Platform</h4>
          <ul className="space-y-2 text-xs">
            <li><Link href="/dashboard" className="hover:text-foreground">Dashboard</Link></li>
            <li><Link href="/candidates" className="hover:text-foreground">Candidate Database</Link></li>
            <li><Link href="/jobs" className="hover:text-foreground">Job Openings</Link></li>
            <li><Link href="/login" className="hover:text-foreground">Sign In</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="font-semibold text-foreground mb-3 text-xs uppercase tracking-wider">Compliance</h4>
          <ul className="space-y-2 text-xs">
            <li><a href="#" className="hover:text-foreground">Privacy Policy</a></li>
            <li><a href="#" className="hover:text-foreground">Terms of Service</a></li>
            <li><a href="#" className="hover:text-foreground">Security & GDPR</a></li>
          </ul>
        </div>
      </div>
      <div className="container max-w-7xl mx-auto px-4 sm:px-8 pt-8 mt-8 border-t text-center text-xs text-muted-foreground">
        © {new Date().getFullYear()} RecruitAI SaaS Platform. All rights reserved.
      </div>
    </footer>
  );
}
