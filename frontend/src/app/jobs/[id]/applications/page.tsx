"use client";

import { use } from "react";
import { ApplicationsTable } from "@/features/jobs";

export default function JobApplicationsRoute({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  return <ApplicationsTable jobId={resolvedParams.id} />;
}
