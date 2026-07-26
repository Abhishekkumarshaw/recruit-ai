"use client";

import Link from "next/link";
import { useJobApplications, useUpdateApplicationStatus } from "@/hooks/useJobs";
import { ApplicationStatusBadge } from "./ApplicationStatusBadge";
import { ApplicationStatus } from "@/types/job";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { User, Sparkles, ArrowLeft } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

interface ApplicationsTableProps {
  jobId: string;
}

export function ApplicationsTable({ jobId }: ApplicationsTableProps) {
  const { data: applications, isLoading } = useJobApplications(jobId);
  const statusMutation = useUpdateApplicationStatus(jobId);

  if (isLoading) {
    return (
      <Card>
        <CardHeader><Skeleton className="h-6 w-48" /></CardHeader>
        <CardContent><Skeleton className="h-48 w-full" /></CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6 max-w-5xl mx-auto pb-12">
      <div className="flex items-center justify-between">
        <Link href={`/jobs/${jobId}`}>
          <Button variant="ghost" size="sm">
            <ArrowLeft className="h-4 w-4 mr-1.5" /> Back to Job Details
          </Button>
        </Link>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-xl">Job Applications</CardTitle>
          <CardDescription>Candidate submissions and status workflow for this position.</CardDescription>
        </CardHeader>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Candidate</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="text-center">Match Score</TableHead>
                <TableHead className="hidden md:table-cell">Applied Date</TableHead>
                <TableHead className="w-12 text-right">Update Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {!applications || applications.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={5} className="text-center py-12 text-muted-foreground text-sm">
                    No applications submitted for this job yet.
                  </TableCell>
                </TableRow>
              ) : (
                applications.map((app) => (
                  <TableRow key={app.id} className="hover:bg-muted/40">
                    <TableCell>
                      <div className="flex items-center gap-3">
                        <div className="h-8 w-8 rounded-full bg-secondary flex items-center justify-center">
                          <User className="h-4 w-4 text-muted-foreground" />
                        </div>
                        <div>
                          <Link href={`/candidates/${app.candidate_id}`} className="font-semibold text-xs hover:underline">
                            Candidate #{app.candidate_id.substring(0, 8)}
                          </Link>
                        </div>
                      </div>
                    </TableCell>
                    <TableCell>
                      <ApplicationStatusBadge status={app.status} />
                    </TableCell>
                    <TableCell className="text-center">
                      {app.match_score != null ? (
                        <span className="inline-flex items-center gap-1 font-bold text-xs text-emerald-600">
                          <Sparkles className="h-3 w-3" /> {(app.match_score).toFixed(0)}%
                        </span>
                      ) : (
                        <span className="text-xs text-muted-foreground">—</span>
                      )}
                    </TableCell>
                    <TableCell className="hidden md:table-cell text-xs text-muted-foreground">
                      {new Date(app.applied_at).toLocaleDateString()}
                    </TableCell>
                    <TableCell className="text-right">
                      <DropdownMenu>
                        <DropdownMenuTrigger>
                          <Button variant="outline" size="sm" className="text-xs">
                            Advance Stage
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem onClick={() => statusMutation.mutate({ applicationId: app.id, body: { status: ApplicationStatus.SCREENING } })}>
                            Move to Screening
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => statusMutation.mutate({ applicationId: app.id, body: { status: ApplicationStatus.SHORTLISTED } })}>
                            Shortlist Candidate
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => statusMutation.mutate({ applicationId: app.id, body: { status: ApplicationStatus.INTERVIEW } })}>
                            Schedule Interview
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => statusMutation.mutate({ applicationId: app.id, body: { status: ApplicationStatus.OFFERED } })}>
                            Extend Offer
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => statusMutation.mutate({ applicationId: app.id, body: { status: ApplicationStatus.HIRED } })}>
                            Mark Hired
                          </DropdownMenuItem>
                          <DropdownMenuItem className="text-rose-600" onClick={() => statusMutation.mutate({ applicationId: app.id, body: { status: ApplicationStatus.REJECTED } })}>
                            Reject Candidate
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
