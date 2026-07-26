"use client";

import { useState, useEffect } from "react";
import { useCandidate, useFullAnalysis } from "@/hooks/useCandidates";
import { useJobs } from "@/hooks/useJobs";
import type { CandidateResponse, TimelineEvent, FullAnalysisResponse, AgentResponse, DecisionResponse } from "@/types/candidate";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import { AIAnalysisPanel } from "./AIAnalysisPanel";
import { CandidateTimeline } from "./CandidateTimeline";
import { ResumeUploader } from "./ResumeUploader";
import { toast } from "sonner";
import {
  User, MapPin, Mail, Phone, Briefcase, GraduationCap,
  Code, FileText, Brain, Target, Download,
  Building2, ShieldAlert, MessageSquare, Clock, RefreshCw,
  Sparkles, StickyNote, Send, CheckCircle2, AlertCircle, Layers
} from "lucide-react";
import { cn } from "@/lib/utils";

const tabs = [
  { id: "overview", label: "Overview", icon: User },
  { id: "resume", label: "Resume Viewer", icon: FileText },
  { id: "ai-analysis", label: "AI Multi-Agent", icon: Brain },
  { id: "skill-gap", label: "Skill Gap", icon: Target },
  { id: "company-fit", label: "Company Fit", icon: Building2 },
  { id: "hiring-risk", label: "Hiring Risk", icon: ShieldAlert },
  { id: "interview", label: "Interview Questions", icon: MessageSquare },
  { id: "hiring-decision", label: "Hiring Decision", icon: CheckCircle2 },
  { id: "timeline", label: "Timeline", icon: Clock },
  { id: "notes", label: "Recruiter Notes", icon: StickyNote },
  { id: "activity", label: "Activity Log", icon: Layers },
] as const;

type TabId = (typeof tabs)[number]["id"];

interface CandidateNote {
  id: string;
  author: string;
  text: string;
  timestamp: string;
  tag?: "general" | "interview" | "screening" | "offer";
}

interface CandidateDetailPageProps {
  candidateId: string;
}

function buildTimeline(c: CandidateResponse): TimelineEvent[] {
  const events: TimelineEvent[] = [
    {
      id: "evt-1",
      type: "resume_uploaded",
      title: "Candidate Created",
      description: c.resume_file_name ? `Uploaded file: ${c.resume_file_name}` : "Profile manually created",
      timestamp: c.created_at,
    },
  ];
  if (c.is_parsed) {
    events.push({
      id: "evt-2",
      type: "resume_parsed",
      title: "Resume NLP Extracted",
      description: `Identified ${c.skills.length} skills, ${c.experience.length} roles, and ${c.education.length} education entries`,
      timestamp: c.updated_at,
    });
  }
  return events;
}

export function CandidateDetailPage({ candidateId }: CandidateDetailPageProps) {
  const { data: candidate, isLoading, refetch, isRefetching } = useCandidate(candidateId);
  const { data: jobsData } = useJobs({ page: 1, page_size: 50 });
  const fullAnalysisMutation = useFullAnalysis();

  const [activeTab, setActiveTab] = useState<TabId>("overview");
  const [selectedJobId, setSelectedJobId] = useState<string>("");
  const [analysisResult, setAnalysisResult] = useState<FullAnalysisResponse | null>(null);

  // Candidate Notes state (persisted locally per candidate)
  const [notes, setNotes] = useState<CandidateNote[]>([]);
  const [newNoteText, setNewNoteText] = useState("");
  const [noteTag, setNoteTag] = useState<CandidateNote["tag"]>("general");

  useEffect(() => {
    if (jobsData?.jobs && jobsData.jobs.length > 0 && !selectedJobId) {
      setSelectedJobId(jobsData.jobs[0].id);
    }
  }, [jobsData, selectedJobId]);

  useEffect(() => {
    if (candidateId) {
      const stored = localStorage.getItem(`candidate_notes_${candidateId}`);
      if (stored) {
        try {
          setNotes(JSON.parse(stored));
        } catch {
          setNotes([]);
        }
      }
    }
  }, [candidateId]);

  const handleAddNote = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newNoteText.trim()) return;

    const note: CandidateNote = {
      id: Date.now().toString(),
      author: "Recruiter Admin",
      text: newNoteText.trim(),
      timestamp: new Date().toISOString(),
      tag: noteTag,
    };
    const updated = [note, ...notes];
    setNotes(updated);
    localStorage.setItem(`candidate_notes_${candidateId}`, JSON.stringify(updated));
    setNewNoteText("");
    toast.success("Recruiter note saved successfully!");
  };

  const handleRunFullAnalysis = async () => {
    if (!candidate) return;
    const activeJob = jobsData?.jobs.find((j) => j.id === selectedJobId) || jobsData?.jobs[0];
    
    const candidateText = [
      candidate.name,
      candidate.summary,
      `Skills: ${candidate.skills.join(", ")}`,
      `Experience: ${candidate.experience.map((e) => `${e.title} at ${e.company}: ${e.description}`).join(". ")}`,
    ].filter(Boolean).join("\n");

    const jobText = activeJob
      ? `${activeJob.title}\n${activeJob.department || ""}\nRequired Skills: ${activeJob.required_skills.join(", ")}`
      : "General Software Engineering Role";

    try {
      toast.info("Triggering Multi-Agent AI Orchestration pipeline...");
      const result = await fullAnalysisMutation.mutateAsync({
        candidate_id: candidate.id,
        job_id: selectedJobId || candidate.id,
        candidate_text: candidateText,
        job_text: jobText,
      });
      setAnalysisResult(result);
      toast.success("AI Multi-Agent evaluation completed!");
      setActiveTab("ai-analysis");
    } catch (err) {
      console.error(err);
      toast.error("Failed to execute AI analysis. Please check AI provider configuration.");
    }
  };

  const handleDownloadResume = () => {
    if (!candidate?.resume_file_name) {
      toast.error("No raw resume document file available for download.");
      return;
    }
    toast.success(`Preparing download for ${candidate.resume_file_name}`);
    // Download simulated or live endpoint
    const element = document.createElement("a");
    const file = new Blob([candidate.summary || `Resume text for ${candidate.name}`], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = candidate.resume_file_name || `${candidate.name || "candidate"}_resume.txt`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-20 w-full" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Skeleton className="h-64 md:col-span-2" />
          <Skeleton className="h-64" />
        </div>
      </div>
    );
  }

  if (!candidate) {
    return (
      <Card className="p-8 text-center">
        <AlertCircle className="h-10 w-10 text-amber-500 mx-auto mb-3" />
        <CardTitle>Candidate Not Found</CardTitle>
        <CardDescription className="mt-1">The requested candidate profile does not exist or was deleted.</CardDescription>
      </Card>
    );
  }

  const timeline = buildTimeline(candidate);
  const selectedJob = jobsData?.jobs.find((j) => j.id === selectedJobId);

  return (
    <div className="space-y-6">
      {/* Workspace Header */}
      <Card className="border-l-4 border-l-primary shadow-sm">
        <CardContent className="p-6">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
            <div className="flex items-start gap-4">
              <div className="h-16 w-16 rounded-full bg-primary/10 text-primary flex items-center justify-center font-bold text-2xl shrink-0 border border-primary/20">
                {candidate.name ? candidate.name.slice(0, 2).toUpperCase() : <User className="h-8 w-8" />}
              </div>
              <div className="space-y-1">
                <div className="flex items-center gap-3 flex-wrap">
                  <h1 className="text-2xl font-bold tracking-tight">{candidate.name || "Unnamed Candidate"}</h1>
                  <Badge variant={candidate.is_parsed ? "default" : "secondary"}>
                    {candidate.is_parsed ? "NLP Parsed" : "Raw Document"}
                  </Badge>
                  {candidate.total_experience_years !== undefined && (
                    <Badge variant="outline" className="font-mono">
                      {candidate.total_experience_years} YOE
                    </Badge>
                  )}
                </div>
                <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground pt-1">
                  {candidate.email && <span className="inline-flex items-center gap-1.5"><Mail className="h-3.5 w-3.5 text-primary" />{candidate.email}</span>}
                  {candidate.phone && <span className="inline-flex items-center gap-1.5"><Phone className="h-3.5 w-3.5 text-primary" />{candidate.phone}</span>}
                  {candidate.location && <span className="inline-flex items-center gap-1.5"><MapPin className="h-3.5 w-3.5 text-primary" />{candidate.location}</span>}
                </div>
              </div>
            </div>

            {/* Header Controls */}
            <div className="flex flex-wrap items-center gap-3 shrink-0">
              {jobsData?.jobs && jobsData.jobs.length > 0 && (
                <div className="flex items-center gap-2 bg-secondary/50 p-1.5 rounded-lg border">
                  <Briefcase className="h-4 w-4 text-muted-foreground ml-1" />
                  <select
                    value={selectedJobId}
                    onChange={(e) => setSelectedJobId(e.target.value)}
                    aria-label="Select target job opening for evaluation"
                    className="bg-transparent text-xs font-medium focus:outline-none cursor-pointer max-w-[180px] truncate"
                  >
                    {jobsData.jobs.map((job) => (
                      <option key={job.id} value={job.id}>
                        Target: {job.title}
                      </option>
                    ))}
                  </select>
                </div>
              )}

              <Button
                onClick={handleRunFullAnalysis}
                disabled={fullAnalysisMutation.isPending}
                className="gap-2 shadow-sm"
                aria-label="Run AI Multi-Agent Evaluation Pipeline"
              >
                <Sparkles className="h-4 w-4 text-amber-300 animate-pulse" />
                {fullAnalysisMutation.isPending ? "Evaluating AI..." : "Run AI Analysis"}
              </Button>

              <Button onClick={handleDownloadResume} variant="outline" size="sm" className="gap-1.5" aria-label="Download Candidate Resume Document">
                <Download className="h-4 w-4" /> Download Resume
              </Button>

              <Button onClick={() => refetch()} variant="ghost" size="icon" title="Refresh Profile" aria-label="Refresh Candidate Profile">
                <RefreshCw className={cn("h-4 w-4", isRefetching && "animate-spin")} />
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Recruiter Workspace Tabs */}
      <div className="border-b bg-card rounded-t-lg shadow-sm">
        <nav className="flex gap-1 overflow-x-auto p-2 scrollbar-none" role="tablist" aria-label="Candidate Workspace Tabs">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              role="tab"
              aria-selected={activeTab === tab.id}
              aria-controls={`tabpanel-${tab.id}`}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "inline-flex items-center gap-2 px-3.5 py-2 text-xs font-semibold rounded-md whitespace-nowrap transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
                activeTab === tab.id
                  ? "bg-primary text-primary-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground hover:bg-secondary/60"
              )}
            >
              <tab.icon className="h-4 w-4" />
              {tab.label}
              {tab.id === "notes" && notes.length > 0 && (
                <span className="ml-1 px-1.5 py-0.2 text-[10px] bg-primary-foreground/20 rounded-full">
                  {notes.length}
                </span>
              )}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Panels */}
      {activeTab === "overview" && <OverviewTab candidate={candidate} />}
      {activeTab === "resume" && <ResumeTab candidate={candidate} onDownload={handleDownloadResume} />}
      {activeTab === "ai-analysis" && (
        <AIAnalysisPanel
          decision={analysisResult?.decision}
          resumeAnalysis={analysisResult?.reports["resume"]}
          skillGap={analysisResult?.reports["skill_gap"]}
          companyFit={analysisResult?.reports["company_fit"]}
          hiringRisk={analysisResult?.reports["hiring_risk"]}
          interviewQuestions={analysisResult?.reports["interview"]}
          isLoading={fullAnalysisMutation.isPending}
        />
      )}
      {activeTab === "skill-gap" && (
        <AgentDetailCard
          title="Skill Gap Analysis"
          data={analysisResult?.reports["skill_gap"]}
          jobTitle={selectedJob?.title}
          icon={Target}
        />
      )}
      {activeTab === "company-fit" && (
        <AgentDetailCard
          title="Company & Culture Fit"
          data={analysisResult?.reports["company_fit"]}
          jobTitle={selectedJob?.title}
          icon={Building2}
        />
      )}
      {activeTab === "hiring-risk" && (
        <AgentDetailCard
          title="Hiring Risk Assessment"
          data={analysisResult?.reports["hiring_risk"]}
          jobTitle={selectedJob?.title}
          icon={ShieldAlert}
        />
      )}
      {activeTab === "interview" && (
        <AgentDetailCard
          title="AI-Generated Interview Questions"
          data={analysisResult?.reports["interview"]}
          jobTitle={selectedJob?.title}
          icon={MessageSquare}
        />
      )}
      {activeTab === "hiring-decision" && (
        <HiringDecisionTab
          decision={analysisResult?.decision}
          candidateName={candidate.name}
          jobTitle={selectedJob?.title}
        />
      )}
      {activeTab === "timeline" && <CandidateTimeline events={timeline} />}
      {activeTab === "notes" && (
        <NotesTab
          notes={notes}
          newNoteText={newNoteText}
          noteTag={noteTag}
          setNewNoteText={setNewNoteText}
          setNoteTag={setNoteTag}
          onAddNote={handleAddNote}
        />
      )}
      {activeTab === "activity" && <ActivityLogTab candidate={candidate} />}
    </div>
  );
}

// ─── Sub-Tab Component: Overview ──────────────────────
function OverviewTab({ candidate }: { candidate: CandidateResponse }) {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Summary */}
      <Card className="lg:col-span-2 shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <FileText className="h-5 w-5 text-primary" /> Professional Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            {candidate.summary || "No executive summary parsed yet."}
          </p>
        </CardContent>
      </Card>

      {/* Quick Metrics */}
      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg">Candidate Profile Quick Info</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3.5 text-sm">
          <div className="flex justify-between items-center pb-2 border-b">
            <span className="text-muted-foreground">Total Experience</span>
            <span className="font-semibold">{candidate.total_experience_years ?? 0} Years</span>
          </div>
          <div className="flex justify-between items-center pb-2 border-b">
            <span className="text-muted-foreground">Extracted Skills</span>
            <span className="font-semibold">{candidate.skills.length} Skills</span>
          </div>
          <div className="flex justify-between items-center pb-2 border-b">
            <span className="text-muted-foreground">Education Degrees</span>
            <span className="font-semibold">{candidate.education.length} Records</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-muted-foreground">Parsing Status</span>
            <Badge variant={candidate.is_parsed ? "default" : "secondary"}>
              {candidate.is_parsed ? "Parsed" : "Pending"}
            </Badge>
          </div>
        </CardContent>
      </Card>

      {/* Skills */}
      <Card className="lg:col-span-3 shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Code className="h-5 w-5 text-primary" /> Skills & Technical Stack
          </CardTitle>
        </CardHeader>
        <CardContent>
          {candidate.skills.length ? (
            <div className="flex flex-wrap gap-2">
              {candidate.skills.map((skill) => (
                <span
                  key={skill}
                  className="text-xs bg-primary/10 text-primary border border-primary/20 px-3 py-1.5 rounded-full font-medium"
                >
                  {skill}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">No skills identified.</p>
          )}
        </CardContent>
      </Card>

      {/* Work Experience */}
      <Card className="lg:col-span-3 shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Briefcase className="h-5 w-5 text-primary" /> Career Experience
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {candidate.experience.length ? (
            candidate.experience.map((exp, i) => (
              <div key={i} className="border-l-2 border-primary/40 pl-4 py-1 space-y-1">
                <div className="flex items-center justify-between">
                  <h4 className="font-semibold text-sm">{exp.title || "Role Title"}</h4>
                  <span className="text-xs text-muted-foreground font-mono">
                    {exp.start_date || "?"} — {exp.end_date || "Present"}
                  </span>
                </div>
                <p className="text-xs text-muted-foreground font-medium">
                  {exp.company} {exp.location ? `· ${exp.location}` : ""}
                </p>
                {exp.description && (
                  <p className="text-xs text-muted-foreground mt-1.5 leading-relaxed">{exp.description}</p>
                )}
                {exp.technologies?.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {exp.technologies.map((tech) => (
                      <span key={tech} className="text-[10px] bg-secondary px-2 py-0.5 rounded text-muted-foreground">
                        {tech}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))
          ) : (
            <p className="text-sm text-muted-foreground">No experience items parsed.</p>
          )}
        </CardContent>
      </Card>

      {/* Education */}
      <Card className="lg:col-span-3 shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <GraduationCap className="h-5 w-5 text-primary" /> Education
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {candidate.education.length ? (
            candidate.education.map((edu, i) => (
              <div key={i} className="border-l-2 border-violet-500/40 pl-4 py-1">
                <p className="font-semibold text-sm">
                  {edu.degree || "Degree"} {edu.field_of_study ? `in ${edu.field_of_study}` : ""}
                </p>
                <p className="text-xs text-muted-foreground">{edu.institution}</p>
                <p className="text-xs text-muted-foreground font-mono mt-0.5">
                  {edu.start_year || "?"} - {edu.end_year || "?"}
                </p>
              </div>
            ))
          ) : (
            <p className="text-sm text-muted-foreground">No education history recorded.</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

// ─── Sub-Tab Component: Resume Viewer ─────────────────
function ResumeTab({ candidate, onDownload }: { candidate: CandidateResponse; onDownload: () => void }) {
  return (
    <div className="space-y-6">
      <Card className="shadow-sm">
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle className="text-lg">Resume Document</CardTitle>
            <CardDescription>
              {candidate.resume_file_name || "Document Preview"} ({candidate.resume_file_type?.toUpperCase() || "PDF"})
            </CardDescription>
          </div>
          <Button onClick={onDownload} variant="outline" size="sm" className="gap-2">
            <Download className="h-4 w-4" /> Download File
          </Button>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="p-6 bg-muted/40 rounded-lg border font-mono text-xs leading-relaxed max-h-[500px] overflow-y-auto whitespace-pre-wrap">
            {candidate.summary || `=== RAW EXTRACTED RESUME TEXT FOR ${candidate.name || "CANDIDATE"} ===\n\nSkills: ${candidate.skills.join(", ")}\n\nExperience:\n${candidate.experience.map((e) => `- ${e.title} at ${e.company} (${e.start_date} - ${e.end_date}): ${e.description}`).join("\n")}`}
          </div>
        </CardContent>
      </Card>

      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-base">Upload Replacement Resume</CardTitle>
        </CardHeader>
        <CardContent>
          <ResumeUploader />
        </CardContent>
      </Card>
    </div>
  );
}

// ─── Sub-Tab Component: Agent Detail ──────────────────
function AgentDetailCard({
  title,
  data,
  jobTitle,
  icon: Icon,
}: {
  title: string;
  data?: AgentResponse | null;
  jobTitle?: string;
  icon: React.ComponentType<{ className?: string }>;
}) {
  if (!data) {
    return (
      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Icon className="h-5 w-5 text-primary" /> {title}
          </CardTitle>
        </CardHeader>
        <CardContent className="text-center py-8">
          <Brain className="h-10 w-10 text-muted-foreground mx-auto mb-3 animate-bounce" />
          <p className="text-sm font-medium">No evaluation available yet for target role {jobTitle ? `"${jobTitle}"` : ""}.</p>
          <p className="text-xs text-muted-foreground mt-1">
            Click &quot;Run AI Analysis&quot; in the header bar to trigger the multi-agent engine.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="shadow-sm border-l-4 border-l-primary">
      <CardHeader className="flex flex-row items-center justify-between">
        <div className="space-y-1">
          <CardTitle className="text-lg flex items-center gap-2">
            <Icon className="h-5 w-5 text-primary" /> {title}
          </CardTitle>
          {jobTitle && <CardDescription>Evaluated against role: {jobTitle}</CardDescription>}
        </div>
        <div className="text-right">
          <span className="text-3xl font-extrabold text-primary">{data.score.toFixed(1)}</span>
          <span className="text-xs text-muted-foreground block">/ 10 Score</span>
        </div>
      </CardHeader>
      <CardContent className="space-y-6 pt-2">
        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-2">Executive Summary</h4>
          <p className="text-sm leading-relaxed bg-secondary/30 p-3.5 rounded-md border">{data.explanation}</p>
        </div>

        {data.evidence?.length > 0 && (
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-2">Key Evidence & Findings</h4>
            <ul className="space-y-1.5">
              {data.evidence.map((ev, i) => (
                <li key={i} className="text-xs flex items-start gap-2 text-muted-foreground">
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500 shrink-0 mt-0.5" />
                  <span>{ev}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {data.recommendations?.length > 0 && (
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-2">Actionable Recommendations</h4>
            <ul className="space-y-1.5">
              {data.recommendations.map((rec, i) => (
                <li key={i} className="text-xs flex items-start gap-2 font-medium">
                  <Sparkles className="h-3.5 w-3.5 text-amber-500 shrink-0 mt-0.5" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

// ─── Sub-Tab Component: Hiring Decision ────────────────
function HiringDecisionTab({
  decision,
  candidateName,
  jobTitle,
}: {
  decision?: DecisionResponse | null;
  candidateName?: string;
  jobTitle?: string;
}) {
  if (!decision) {
    return (
      <Card className="shadow-sm">
        <CardContent className="text-center py-10">
          <CheckCircle2 className="h-10 w-10 text-muted-foreground mx-auto mb-3" />
          <p className="text-sm font-medium">Hiring recommendation not generated yet.</p>
          <p className="text-xs text-muted-foreground mt-1">Run the AI Multi-Agent pipeline to compute final recommendation.</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="shadow-sm border-2">
      <CardHeader>
        <CardTitle className="text-xl">Final Hiring Decision & Recommendation</CardTitle>
        <CardDescription>
          Evaluation for {candidateName} {jobTitle ? `for role: ${jobTitle}` : ""}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="flex items-center gap-6 bg-secondary/40 p-4 rounded-lg border">
          <div className="space-y-1">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Decision</span>
            <div className="text-2xl font-black text-primary">{decision.decision}</div>
          </div>
          <div className="h-10 w-px bg-border" />
          <div className="space-y-1">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Composite Score</span>
            <div className="text-2xl font-black">{decision.score.toFixed(1)} / 10</div>
          </div>
          <div className="h-10 w-px bg-border" />
          <div className="space-y-1">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Confidence</span>
            <div className="text-2xl font-black">{Math.round((decision.confidence || 0.9) * 100)}%</div>
          </div>
        </div>

        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-2">Rationale</h4>
          <p className="text-sm leading-relaxed">{decision.explanation}</p>
        </div>
      </CardContent>
    </Card>
  );
}

// ─── Sub-Tab Component: Recruiter Notes ───────────────
function NotesTab({
  notes,
  newNoteText,
  noteTag,
  setNewNoteText,
  setNoteTag,
  onAddNote,
}: {
  notes: CandidateNote[];
  newNoteText: string;
  noteTag: CandidateNote["tag"];
  setNewNoteText: (val: string) => void;
  setNoteTag: (val: CandidateNote["tag"]) => void;
  onAddNote: (e: React.FormEvent) => void;
}) {
  return (
    <div className="space-y-6">
      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <StickyNote className="h-5 w-5 text-primary" /> Add Recruiter Note
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={onAddNote} className="space-y-4">
            <textarea
              value={newNoteText}
              onChange={(e) => setNewNoteText(e.target.value)}
              placeholder="Type interview notes, feedback, or recruiter comments here..."
              rows={3}
              className="w-full p-3 rounded-md border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary"
            />
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="text-xs text-muted-foreground font-medium">Tag:</span>
                {(["general", "screening", "interview", "offer"] as const).map((t) => (
                  <button
                    key={t}
                    type="button"
                    onClick={() => setNoteTag(t)}
                    className={cn(
                      "text-xs px-2.5 py-1 rounded-full capitalize transition-colors",
                      noteTag === t ? "bg-primary text-primary-foreground" : "bg-secondary text-muted-foreground"
                    )}
                  >
                    {t}
                  </button>
                ))}
              </div>
              <Button type="submit" size="sm" className="gap-1.5">
                <Send className="h-3.5 w-3.5" /> Save Note
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <Card className="shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg">Recruiter Notes History ({notes.length})</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {notes.length > 0 ? (
            notes.map((note) => (
              <div key={note.id} className="p-4 rounded-lg border bg-card space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-xs">{note.author}</span>
                    <Badge variant="outline" className="capitalize text-[10px]">
                      {note.tag}
                    </Badge>
                  </div>
                  <span className="text-[11px] text-muted-foreground font-mono">
                    {new Date(note.timestamp).toLocaleString()}
                  </span>
                </div>
                <p className="text-sm text-foreground whitespace-pre-wrap">{note.text}</p>
              </div>
            ))
          ) : (
            <p className="text-sm text-muted-foreground text-center py-6">No recruiter notes added yet.</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

// ─── Sub-Tab Component: Activity Log ──────────────────
function ActivityLogTab({ candidate }: { candidate: CandidateResponse }) {
  return (
    <Card className="shadow-sm">
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <Layers className="h-5 w-5 text-primary" /> Profile Activity & System Logs
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="p-3 rounded border text-xs flex justify-between items-center">
          <div>
            <span className="font-semibold">Candidate Record Created</span>
            <p className="text-muted-foreground">ID: {candidate.id}</p>
          </div>
          <span className="font-mono text-muted-foreground">{new Date(candidate.created_at).toLocaleString()}</span>
        </div>
        <div className="p-3 rounded border text-xs flex justify-between items-center">
          <div>
            <span className="font-semibold">Last NLP Extraction Sync</span>
            <p className="text-muted-foreground">Status: {candidate.is_parsed ? "Success" : "Pending"}</p>
          </div>
          <span className="font-mono text-muted-foreground">{new Date(candidate.updated_at).toLocaleString()}</span>
        </div>
      </CardContent>
    </Card>
  );
}
