"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { SkillsInput } from "./SkillsInput";
import { SalaryRangeInput } from "./SalaryRangeInput";
import { WorkMode, type CreateJobRequest, type JobResponse } from "@/types/job";
import { Loader2, Sparkles } from "lucide-react";

interface JobFormProps {
  initialData?: JobResponse;
  onSubmit: (data: CreateJobRequest) => Promise<void>;
  isLoading?: boolean;
}

export function JobForm({ initialData, onSubmit, isLoading }: JobFormProps) {
  const router = useRouter();
  const [formData, setFormData] = useState<CreateJobRequest>({
    title: initialData?.title || "",
    department: initialData?.department || "",
    location: initialData?.location || "",
    description: initialData?.description || "",
    responsibilities: initialData?.responsibilities || "",
    required_skills: initialData?.required_skills || [],
    preferred_skills: initialData?.preferred_skills || [],
    tools_technologies: initialData?.tools_technologies || [],
    experience_min: initialData?.experience_min,
    experience_max: initialData?.experience_max,
    salary_min: initialData?.salary_min,
    salary_max: initialData?.salary_max,
    salary_currency: initialData?.salary_currency || "USD",
    work_mode: initialData?.work_mode || WorkMode.ONSITE,
    employment_type: initialData?.employment_type || "full_time",
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await onSubmit(formData);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6 max-w-4xl mx-auto">
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Basic Information</CardTitle>
          <CardDescription>Role details and organizational taxonomy.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="title">Job Title *</Label>
            <Input
              id="title"
              required
              placeholder="e.g. Senior Full Stack Engineer"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="department">Department</Label>
              <Input
                id="department"
                placeholder="e.g. Engineering, Product"
                value={formData.department || ""}
                onChange={(e) => setFormData({ ...formData, department: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="location">Location</Label>
              <Input
                id="location"
                placeholder="e.g. San Francisco, CA"
                value={formData.location || ""}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>Work Mode</Label>
              <Select
                value={formData.work_mode}
                onValueChange={(val) => val && setFormData({ ...formData, work_mode: val as WorkMode })}
              >
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value={WorkMode.REMOTE}>Remote</SelectItem>
                  <SelectItem value={WorkMode.HYBRID}>Hybrid</SelectItem>
                  <SelectItem value={WorkMode.ONSITE}>On-Site</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label>Employment Type</Label>
              <Select
                value={formData.employment_type}
                onValueChange={(val) => setFormData({ ...formData, employment_type: val || "full_time" })}
              >
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="full_time">Full-Time</SelectItem>
                  <SelectItem value="part_time">Part-Time</SelectItem>
                  <SelectItem value="contract">Contract</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Description & Responsibilities</CardTitle>
          <CardDescription>Detailed job specification. AI automatically extracts embeddings from text.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="description">Job Description (min 50 chars) *</Label>
            <Textarea
              id="description"
              required
              rows={6}
              placeholder="Paste full job description here..."
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="responsibilities">Key Responsibilities</Label>
            <Textarea
              id="responsibilities"
              rows={4}
              placeholder="List core duties..."
              value={formData.responsibilities || ""}
              onChange={(e) => setFormData({ ...formData, responsibilities: e.target.value })}
            />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Skills & Experience Requirements</CardTitle>
          <CardDescription>Define skill criteria for AI candidate matching.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Required Skills</Label>
            <SkillsInput
              value={formData.required_skills || []}
              onChange={(skills) => setFormData({ ...formData, required_skills: skills })}
              placeholder="Add required skill (e.g. Python, React)..."
            />
          </div>

          <div className="space-y-2">
            <Label>Preferred / Nice-to-have Skills</Label>
            <SkillsInput
              value={formData.preferred_skills || []}
              onChange={(skills) => setFormData({ ...formData, preferred_skills: skills })}
              placeholder="Add preferred skill..."
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
            <div className="space-y-2">
              <Label>Experience Range (Years)</Label>
              <div className="grid grid-cols-2 gap-2">
                <Input
                  type="number"
                  placeholder="Min Yrs"
                  value={formData.experience_min ?? ""}
                  onChange={(e) => setFormData({ ...formData, experience_min: e.target.value ? Number(e.target.value) : undefined })}
                />
                <Input
                  type="number"
                  placeholder="Max Yrs"
                  value={formData.experience_max ?? ""}
                  onChange={(e) => setFormData({ ...formData, experience_max: e.target.value ? Number(e.target.value) : undefined })}
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label>Salary Range</Label>
              <SalaryRangeInput
                min={formData.salary_min}
                max={formData.salary_max}
                currency={formData.salary_currency}
                onMinChange={(val) => setFormData({ ...formData, salary_min: val })}
                onMaxChange={(val) => setFormData({ ...formData, salary_max: val })}
                onCurrencyChange={(curr) => setFormData({ ...formData, salary_currency: curr })}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="flex justify-end gap-3 pt-2">
        <Button type="button" variant="outline" onClick={() => router.back()}>
          Cancel
        </Button>
        <Button type="submit" disabled={isLoading} className="shadow-md shadow-primary/25">
          {isLoading ? (
            <>
              <Loader2 className="h-4 w-4 mr-2 animate-spin" /> Processing AI Extraction...
            </>
          ) : (
            <>
              <Sparkles className="h-4 w-4 mr-2" /> {initialData ? "Update Job" : "Publish Job"}
            </>
          )}
        </Button>
      </div>
    </form>
  );
}
