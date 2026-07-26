"use client";

import { useState } from "react";
import { useSemanticSearch } from "@/hooks/useCandidates";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Search, Sparkles, User, CheckCircle, XCircle } from "lucide-react";
import Link from "next/link";

export function SemanticSearchPage() {
  const [inputValue, setInputValue] = useState("");
  const [query, setQuery] = useState("");

  const { data: results, isLoading, isFetching } = useSemanticSearch(query, 20);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setQuery(inputValue);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold tracking-tight flex items-center gap-2">
          <Sparkles className="h-7 w-7 text-primary" />
          Semantic Search
        </h2>
        <p className="text-muted-foreground">
          Find candidates using natural language queries powered by AI embeddings.
        </p>
      </div>

      {/* Search Bar */}
      <Card>
        <CardContent className="pt-6">
          <form onSubmit={handleSearch} className="flex gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder='Try "Senior Python developer with AWS and Kubernetes experience"...'
                className="pl-10 text-sm"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
              />
            </div>
            <Button type="submit" disabled={inputValue.length < 3}>
              <Search className="h-4 w-4 mr-2" /> Search
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Results */}
      {isLoading || isFetching ? (
        <div className="space-y-3">
          {Array.from({ length: 5 }).map((_, i) => (
            <Card key={i}>
              <CardContent className="flex items-center gap-4 py-4">
                <Skeleton className="h-10 w-10 rounded-full" />
                <div className="flex-1 space-y-2">
                  <Skeleton className="h-4 w-48" />
                  <Skeleton className="h-3 w-64" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : results && results.length > 0 ? (
        <div className="space-y-3">
          <p className="text-sm text-muted-foreground">{results.length} results found</p>
          {results.map((c) => (
            <Card key={c.id} className="hover:shadow-md transition-shadow">
              <CardContent className="flex items-center gap-4 py-4">
                <div className="h-10 w-10 rounded-full bg-secondary flex items-center justify-center shrink-0">
                  <User className="h-5 w-5 text-muted-foreground" />
                </div>
                <div className="flex-1 min-w-0">
                  <Link href={`/candidates/${c.id}`} className="font-medium text-sm hover:underline">
                    {c.name || "Unnamed"}
                  </Link>
                  <p className="text-xs text-muted-foreground truncate">{c.email || "No email"}</p>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {c.skills.slice(0, 5).map((s) => (
                      <span key={s} className="text-xs bg-primary/10 text-primary px-2 py-0.5 rounded-full">{s}</span>
                    ))}
                    {c.skills.length > 5 && (
                      <span className="text-xs text-muted-foreground">+{c.skills.length - 5}</span>
                    )}
                  </div>
                </div>
                <div className="text-right shrink-0 space-y-1">
                  <p className="text-sm font-medium">{c.total_experience_years ?? "—"} yrs</p>
                  {c.is_parsed ? (
                    <span className="inline-flex items-center gap-1 text-xs text-emerald-600"><CheckCircle className="h-3 w-3" />Parsed</span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-xs text-amber-600"><XCircle className="h-3 w-3" />Pending</span>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : query.length >= 3 ? (
        <Card>
          <CardContent className="py-12 text-center">
            <Search className="h-10 w-10 text-muted-foreground mx-auto mb-3" />
            <p className="text-sm text-muted-foreground">No candidates matched your query.</p>
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
