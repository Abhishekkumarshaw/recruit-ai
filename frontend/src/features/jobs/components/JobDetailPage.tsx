"use client";

import Link from "next/link";
import { useJob } from "@/hooks/useJobs";
import { JobStatusBadge } from "./JobStatusBadge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Building2, MapPin, Briefcase, DollarSign, Users, Edit, Sparkles, ArrowLeft } from "lucide-react";

interface JobDetailPageProps {
  jobId: string;
}

export function JobDetailPage({ jobId }: JobDetailPageProps) {
  const { data: job, isLoading, isError } = useJob(jobId);

  if (isLoading) {
    return (
      <div className="space-y-6 max-w-5xl mx-auto">
        <Skeleton className="h-8 w-48" />
        <Card><CardContent className="h-64 pt-6"><Skeleton className="h-full w-full" /></CardContent></Card>
      </div>
    );
  }

  if (isError || !job) {
    return (
      <div className="text-center py-16 space-y-4">
        <h2 className="text-xl font-bold">Job Not Found</h2>
        <Link href="/jobs"><Button variant="outline"><ArrowLeft className="h-4 w-4 mr-2" /> Back to Jobs</Button></Link>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-5xl mx-auto pb-12">
      {/* Top Breadcrumb Nav */}
      <div className="flex items-center justify-between">
        <Link href="/jobs">
          <Button variant="ghost" size="sm">
            <ArrowLeft className="h-4 w-4 mr-1.5" /> Back to Job Openings
          </Button>
        </Link>
        <div className="flex items-center gap-2">
          <Link href={`/jobs/${jobId}/applications`}>
            <Button size="sm" variant="outline">
              <Users className="h-4 w-4 mr-1.5" /> View Applications
            </Button>
          </Link>
          <Link href={`/jobs/${jobId}/edit`}>
            <Button size="sm">
              <Edit className="h-4 w-4 mr-1.5" /> Edit Job
            </Button>
          </Link>
        </div>
      </div>

      {/* Main Job Overview Card */}
      <Card className="border-t-4 border-t-primary">
        <CardHeader className="space-y-4">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-foreground">{job.title}</h1>
              <div className="flex flex-wrap items-center gap-4 text-xs text-muted-foreground pt-1">
                {job.department && <span className="flex items-center gap-1"><Building2 className="h-3.5 w-3.5" /> {job.department}</span>}
                {job.location && <span className="flex items-center gap-1"><MapPin className="h-3.5 w-3.5" /> {job.location}</span>}
                <span className="flex items-center gap-1 capitalize"><Briefcase className="h-3.5 w-3.5" /> {job.work_mode} • {job.employment_type}</span>
                {job.salary_min && (
                  <span className="flex items-center gap-1 font-semibold text-foreground">
                    <DollarSign className="h-3.5 w-3.5 text-emerald-500" />
                    {job.salary_min.toLocaleString()} - {job.salary_max?.toLocaleString()} {job.salary_currency}
                  </span>
                )}
              </div>
            </div>
            <JobStatusBadge status={job.status} className="text-sm px-3 py-1" />
          </div>
        </CardHeader>
        <CardContent className="space-y-6 border-t pt-6">
          {/* Description */}
          <div className="space-y-2">
            <h3 className="text-sm font-semibold text-foreground uppercase tracking-wider">Job Description</h3>
            <p className="text-sm text-muted-foreground leading-relaxed whitespace-pre-line">{job.description}</p>
          </div>

          {/* Responsibilities */}
          {job.responsibilities && (
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-foreground uppercase tracking-wider">Key Responsibilities</h3>
              <p className="text-sm text-muted-foreground leading-relaxed whitespace-pre-line">{job.responsibilities}</p>
            </div>
          )}

          {/* Required Skills */}
          {job.required_skills?.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-foreground uppercase tracking-wider">Required Skills</h3>
              <div className="flex flex-wrap gap-1.5">
                {job.required_skills.map((skill) => (
                  <Badge key={skill} variant="secondary" className="px-2.5 py-1 text-xs">{skill}</Badge>
                ))}
              </div>
            </div>
          )}

          {/* Preferred Skills */}
          {job.preferred_skills?.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-sm font-semibold text-foreground uppercase tracking-wider">Preferred Skills</h3>
              <div className="flex flex-wrap gap-1.5">
                {job.preferred_skills.map((skill) => (
                  <Badge key={skill} variant="outline" className="px-2.5 py-1 text-xs">{skill}</Badge>
                ))}
              </div>
            </div>
          )}

          {/* AI Extracted Data Card */}
          {job.ai_extracted_skills && (
            <div className="p-4 rounded-xl bg-violet-500/5 border border-violet-500/20 space-y-3">
              <div className="flex items-center gap-2 text-xs font-bold text-violet-600 dark:text-violet-400 uppercase tracking-wider">
                <Sparkles className="h-4 w-4" /> AI Extracted Intelligence
              </div>
              <p className="text-xs text-muted-foreground">
                Automated NLP extracted skills, vector embeddings, and semantic index are active for this requisition.
              </p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
