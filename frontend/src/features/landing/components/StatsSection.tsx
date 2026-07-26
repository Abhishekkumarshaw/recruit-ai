"use client";

interface StatItem {
  value: string;
  label: string;
  description: string;
}

const stats: StatItem[] = [
  { value: "85%", label: "Screening Time Saved", description: "Cut resume review time from hours to seconds" },
  { value: "95%+", label: "Matching Accuracy", description: "Proven semantic skill alignment precision" },
  { value: "3.2x", label: "Faster Time-to-Hire", description: "Accelerate recruitment pipeline throughput" },
  { value: "100k+", label: "Resumes Evaluated", description: "Trusted by fast-growing engineering teams" },
];

export function StatsSection() {
  return (
    <section className="py-16 bg-primary text-primary-foreground">
      <div className="container max-w-7xl mx-auto px-4 sm:px-8">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
          {stats.map((stat) => (
            <div key={stat.label} className="space-y-1">
              <div className="text-4xl sm:text-5xl font-extrabold tracking-tight">{stat.value}</div>
              <div className="text-sm font-semibold opacity-90">{stat.label}</div>
              <div className="text-xs opacity-75 hidden sm:block">{stat.description}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
