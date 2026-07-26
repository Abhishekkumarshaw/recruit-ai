"use client";

import { Skeleton } from "@/components/ui/skeleton";
import { TableRow, TableCell } from "@/components/ui/table";
import { Card, CardContent, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Briefcase, Plus } from "lucide-react";
import Link from "next/link";

export function JobTableSkeleton() {
  return (
    <>
      {Array.from({ length: 5 }).map((_, i) => (
        <TableRow key={i}>
          <TableCell><Skeleton className="h-5 w-48" /></TableCell>
          <TableCell><Skeleton className="h-5 w-24" /></TableCell>
          <TableCell><Skeleton className="h-5 w-20" /></TableCell>
          <TableCell><Skeleton className="h-5 w-16" /></TableCell>
          <TableCell><Skeleton className="h-5 w-12" /></TableCell>
          <TableCell><Skeleton className="h-5 w-8" /></TableCell>
        </TableRow>
      ))}
    </>
  );
}

export function EmptyJobsState() {
  return (
    <Card className="text-center py-16 px-4 my-6">
      <CardContent className="space-y-4 max-w-sm mx-auto flex flex-col items-center">
        <div className="p-4 rounded-full bg-secondary text-muted-foreground">
          <Briefcase className="h-8 w-8 text-primary" />
        </div>
        <div className="space-y-1">
          <CardTitle className="text-xl">No Jobs Found</CardTitle>
          <CardDescription className="text-xs">
            Create your first job description or adjust your active search filters.
          </CardDescription>
        </div>
        <Link href="/jobs/new">
          <Button size="sm" className="mt-2">
            <Plus className="h-4 w-4 mr-1.5" /> Create Job Opening
          </Button>
        </Link>
      </CardContent>
    </Card>
  );
}
