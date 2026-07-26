"use client";

import { use } from "react";
import { JobDetailPage } from "@/features/jobs";

export default function JobDetailRoute({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  return <JobDetailPage jobId={resolvedParams.id} />;
}
