"use client";

import {
  Navbar,
  HeroSection,
  FeaturesGrid,
  HowItWorksSection,
  StatsSection,
  CTASection,
  Footer,
} from "@/features/landing";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background text-foreground flex flex-col selection:bg-primary selection:text-primary-foreground">
      <Navbar />
      <main className="flex-1">
        <HeroSection />
        <FeaturesGrid />
        <HowItWorksSection />
        <StatsSection />
        <CTASection />
      </main>
      <Footer />
    </div>
  );
}
