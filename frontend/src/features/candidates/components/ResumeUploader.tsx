"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useUploadResume } from "@/hooks/useCandidates";
import { cn } from "@/lib/utils";

interface ResumeUploaderProps {
  jobId?: string;
  onSuccess?: () => void;
}

export function ResumeUploader({ jobId, onSuccess }: ResumeUploaderProps) {
  const [progress, setProgress] = useState(0);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const uploadMutation = useUploadResume();

  const onDrop = useCallback((accepted: File[]) => {
    if (accepted.length > 0) {
      setSelectedFile(accepted[0]);
      setProgress(0);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  });

  const handleUpload = () => {
    if (!selectedFile) return;
    uploadMutation.mutate(
      {
        file: selectedFile,
        jobId,
        onProgress: (pct) => setProgress(pct),
      },
      {
        onSuccess: () => {
          setSelectedFile(null);
          setProgress(0);
          onSuccess?.();
        },
      }
    );
  };

  const isUploading = uploadMutation.isPending;
  const isSuccess = uploadMutation.isSuccess;
  const isError = uploadMutation.isError;

  return (
    <Card className="border-dashed">
      <CardContent className="p-6">
        <div
          {...getRootProps()}
          className={cn(
            "flex flex-col items-center justify-center rounded-lg border-2 border-dashed p-8 text-center cursor-pointer transition-colors duration-200",
            isDragActive ? "border-primary bg-primary/5" : "border-muted-foreground/25 hover:border-primary/50",
            isUploading && "pointer-events-none opacity-60"
          )}
        >
          <input {...getInputProps()} />

          {isSuccess ? (
            <>
              <CheckCircle className="h-10 w-10 text-emerald-500 mb-3" />
              <p className="text-sm font-medium text-emerald-600">Resume uploaded & parsed successfully!</p>
            </>
          ) : isError ? (
            <>
              <AlertCircle className="h-10 w-10 text-red-500 mb-3" />
              <p className="text-sm font-medium text-red-600">Upload failed. Try again.</p>
            </>
          ) : selectedFile ? (
            <>
              <FileText className="h-10 w-10 text-primary mb-3" />
              <p className="text-sm font-medium">{selectedFile.name}</p>
              <p className="text-xs text-muted-foreground mt-1">
                {(selectedFile.size / 1024).toFixed(1)} KB
              </p>
            </>
          ) : (
            <>
              <Upload className="h-10 w-10 text-muted-foreground mb-3" />
              <p className="text-sm font-medium">
                {isDragActive ? "Drop it here" : "Drag & drop a resume, or click to browse"}
              </p>
              <p className="text-xs text-muted-foreground mt-1">PDF or DOCX, up to 10MB</p>
            </>
          )}
        </div>

        {/* Progress bar */}
        {isUploading && (
          <div className="mt-4 space-y-2">
            <div className="flex items-center gap-2">
              <Loader2 className="h-4 w-4 animate-spin" />
              <span className="text-sm text-muted-foreground">Uploading & parsing...</span>
            </div>
            <div className="w-full h-2 bg-muted rounded-full overflow-hidden">
              <div
                className="h-full bg-primary rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {selectedFile && !isUploading && !isSuccess && (
          <div className="mt-4 flex justify-end">
            <Button onClick={handleUpload}>
              <Upload className="h-4 w-4 mr-2" />
              Upload Resume
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
