"use client";

import { useRouter } from "next/navigation";
import { JobForm } from "@/features/jobs";
import { useCreateJob } from "@/hooks/useJobs";
import type { CreateJobRequest } from "@/types/job";
import { toast } from "sonner";

export default function CreateJobPage() {
  const router = useRouter();
  const createMutation = useCreateJob();

  const handleSubmit = async (data: CreateJobRequest) => {
    try {
      const created = await createMutation.mutateAsync(data);
      toast.success("Job opening created successfully!");
      router.push(`/jobs/${created.id}`);
    } catch {
      toast.error("Failed to create job opening. Please try again.");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Create Job Opening</h1>
        <p className="text-sm text-muted-foreground">Publish a new job requisition to start receiving AI-matched applications.</p>
      </div>

      <JobForm onSubmit={handleSubmit} isLoading={createMutation.isPending} />
    </div>
  );
}
