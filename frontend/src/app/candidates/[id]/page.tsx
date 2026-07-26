"use client";

import { useParams } from "next/navigation";
import { CandidateDetailPage } from "@/features/candidates";

export default function CandidateDetailRoute() {
  const params = useParams();
  const id = params.id as string;
  return <CandidateDetailPage candidateId={id} />;
}
