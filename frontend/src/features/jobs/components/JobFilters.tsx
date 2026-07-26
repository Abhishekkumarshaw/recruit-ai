"use client";

import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Search, RotateCcw } from "lucide-react";
import { JobStatus, WorkMode, type JobListParams } from "@/types/job";

interface JobFiltersProps {
  params: JobListParams;
  onParamsChange: (newParams: JobListParams) => void;
}

export function JobFilters({ params, onParamsChange }: JobFiltersProps) {
  const handleReset = () => {
    onParamsChange({ page: 1, page_size: 15 });
  };

  return (
    <div className="flex flex-wrap items-center gap-3 bg-card p-4 rounded-xl border shadow-sm">
      {/* Search Input */}
      <div className="relative flex-1 min-w-[220px]">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input
          placeholder="Filter by title or department..."
          className="pl-9"
          value={params.search || ""}
          onChange={(e) => onParamsChange({ ...params, search: e.target.value || undefined, page: 1 })}
        />
      </div>

      {/* Status Filter */}
      <Select
        value={params.status || "ALL"}
        onValueChange={(val) =>
          onParamsChange({ ...params, status: !val || val === "ALL" ? undefined : (val as JobStatus), page: 1 })
        }
      >
        <SelectTrigger className="w-[140px]">
          <SelectValue placeholder="Status" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="ALL">All Statuses</SelectItem>
          <SelectItem value={JobStatus.ACTIVE}>Active</SelectItem>
          <SelectItem value={JobStatus.DRAFT}>Draft</SelectItem>
          <SelectItem value={JobStatus.PAUSED}>Paused</SelectItem>
          <SelectItem value={JobStatus.CLOSED}>Closed</SelectItem>
          <SelectItem value={JobStatus.ARCHIVED}>Archived</SelectItem>
        </SelectContent>
      </Select>

      {/* Work Mode Filter */}
      <Select
        value={params.work_mode || "ALL"}
        onValueChange={(val) =>
          onParamsChange({ ...params, work_mode: !val || val === "ALL" ? undefined : (val as WorkMode), page: 1 })
        }
      >
        <SelectTrigger className="w-[140px]">
          <SelectValue placeholder="Work Mode" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="ALL">All Modes</SelectItem>
          <SelectItem value={WorkMode.REMOTE}>Remote</SelectItem>
          <SelectItem value={WorkMode.HYBRID}>Hybrid</SelectItem>
          <SelectItem value={WorkMode.ONSITE}>On-Site</SelectItem>
        </SelectContent>
      </Select>

      {/* Reset */}
      <Button variant="ghost" size="icon" onClick={handleReset} title="Reset filters">
        <RotateCcw className="h-4 w-4 text-muted-foreground" />
      </Button>
    </div>
  );
}
