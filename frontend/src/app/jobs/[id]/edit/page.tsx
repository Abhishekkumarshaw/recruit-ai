"use client";

import { use } from "react";
import { useRouter } from "next/navigation";
import { JobForm } from "@/features/jobs";
import { useJob, useUpdateJob } from "@/hooks/useJobs";
import type { CreateJobRequest } from "@/types/job";
import { Skeleton } from "@/components/ui/skeleton";
import { toast } from "sonner";

export default function EditJobPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const router = useRouter();
  const { data: job, isLoading } = useJob(resolvedParams.id);
  const updateMutation = useUpdateJob();

  const handleSubmit = async (data: CreateJobRequest) => {
    try {
      await updateMutation.mutateAsync({ id: resolvedParams.id, body: data });
      toast.success("Job opening updated successfully!");
      router.push(`/jobs/${resolvedParams.id}`);
    } catch {
      toast.error("Failed to update job opening.");
    }
  };

  if (isLoading) {
    return <div className="space-y-6 max-w-4xl mx-auto"><Skeleton className="h-64 w-full" /></div>;
  }

  if (!job) {
    return <div>Job not found.</div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Edit Job Opening</h1>
        <p className="text-sm text-muted-foreground">Update specifications and skills for {job.title}.</p>
      </div>

      <JobForm initialData={job} onSubmit={handleSubmit} isLoading={updateMutation.isPending} />
    </div>
  );
}
