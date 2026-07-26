"use client";

import { useState } from "react";
import Link from "next/link";
import { useJobs, useDeleteJob } from "@/hooks/useJobs";
import type { JobListParams } from "@/types/job";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { JobStatusBadge } from "./JobStatusBadge";
import { JobFilters } from "./JobFilters";
import { JobTableSkeleton, EmptyJobsState } from "./JobCardSkeleton";
import { Plus, Users, ChevronLeft, ChevronRight, MoreVertical, Edit, Archive, Eye } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

export function JobListPage() {
  const [params, setParams] = useState<JobListParams>({
    page: 1,
    page_size: 15,
  });

  const { data, isLoading } = useJobs(params);
  const deleteMutation = useDeleteJob();

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Job Openings</h1>
          <p className="text-sm text-muted-foreground">Manage active requisitions and candidate applications.</p>
        </div>
        <Link href="/jobs/new">
          <Button size="sm" className="shadow-md shadow-primary/25">
            <Plus className="h-4 w-4 mr-1.5" /> Create Job Opening
          </Button>
        </Link>
      </div>

      {/* Filter Bar */}
      <JobFilters params={params} onParamsChange={setParams} />

      {/* Jobs Table */}
      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Title & Department</TableHead>
                <TableHead className="hidden sm:table-cell">Work Mode</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="hidden md:table-cell text-center">Applicants</TableHead>
                <TableHead className="hidden lg:table-cell">Created</TableHead>
                <TableHead className="w-12 text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <JobTableSkeleton />
              ) : data?.jobs.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="p-0">
                    <EmptyJobsState />
                  </TableCell>
                </TableRow>
              ) : (
                data?.jobs.map((item) => {
                  const j = item;
                  return (
                    <TableRow key={j.id} className="group hover:bg-muted/40">
                      <TableCell>
                        <div className="space-y-0.5">
                          <Link href={`/jobs/${j.id}`} className="font-semibold text-foreground hover:text-primary transition-colors">
                            {j.title}
                          </Link>
                          <div className="text-xs text-muted-foreground">
                            {j.department || "General"} {j.location ? `• ${j.location}` : ""}
                          </div>
                        </div>
                      </TableCell>
                      <TableCell className="hidden sm:table-cell text-xs capitalize text-muted-foreground">
                        {j.work_mode}
                      </TableCell>
                      <TableCell>
                        <JobStatusBadge status={j.status} />
                      </TableCell>
                      <TableCell className="hidden md:table-cell text-center font-medium text-xs">
                        <Link href={`/jobs/${j.id}/applications`} className="inline-flex items-center gap-1 hover:underline">
                          <Users className="h-3.5 w-3.5 text-muted-foreground" />
                          <span>{j.application_count}</span>
                        </Link>
                      </TableCell>
                      <TableCell className="hidden lg:table-cell text-xs text-muted-foreground">
                        {new Date(j.created_at).toLocaleDateString()}
                      </TableCell>
                      <TableCell className="text-right">
                        <DropdownMenu>
                          <DropdownMenuTrigger>
                            <Button variant="ghost" size="icon" className="h-8 w-8">
                              <MoreVertical className="h-4 w-4" />
                            </Button>
                          </DropdownMenuTrigger>
                          <DropdownMenuContent align="end">
                            <DropdownMenuItem>
                              <Link href={`/jobs/${j.id}`} className="flex items-center w-full">
                                <Eye className="h-4 w-4 mr-2" /> View Details
                              </Link>
                            </DropdownMenuItem>
                            <DropdownMenuItem>
                              <Link href={`/jobs/${j.id}/applications`} className="flex items-center w-full">
                                <Users className="h-4 w-4 mr-2" /> Applications
                              </Link>
                            </DropdownMenuItem>
                            <DropdownMenuItem>
                              <Link href={`/jobs/${j.id}/edit`} className="flex items-center w-full">
                                <Edit className="h-4 w-4 mr-2" /> Edit Job
                              </Link>
                            </DropdownMenuItem>
                            <DropdownMenuItem
                              className="text-rose-600 focus:text-rose-600"
                              onClick={() => deleteMutation.mutate(j.id)}
                            >
                              <Archive className="h-4 w-4 mr-2" /> Archive
                            </DropdownMenuItem>
                          </DropdownMenuContent>
                        </DropdownMenu>
                      </TableCell>
                    </TableRow>
                  );
                })
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Pagination */}
      {data && data.total_pages > 1 && (
        <div className="flex items-center justify-between text-xs text-muted-foreground">
          <span>
            Page {data.page} of {data.total_pages} ({data.total} total jobs)
          </span>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              disabled={data.page <= 1}
              onClick={() => setParams((p) => ({ ...p, page: (p.page ?? 1) - 1 }))}
            >
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <Button
              variant="outline"
              size="sm"
              disabled={data.page >= data.total_pages}
              onClick={() => setParams((p) => ({ ...p, page: (p.page ?? 1) + 1 }))}
            >
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
