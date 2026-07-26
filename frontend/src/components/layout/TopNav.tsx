"use client";

import { useAuthStore } from "@/store/useAuthStore";
import { Button } from "@/components/ui/button";
import { LogOut, User } from "lucide-react";
import { ThemeToggle } from "@/components/ThemeToggle";

export function TopNav() {
  const { user, logout } = useAuthStore();

  return (
    <div className="flex items-center p-4 h-full border-b shadow-sm">
      <div className="flex w-full justify-end items-center space-x-4">
        <ThemeToggle />
        <div className="flex items-center space-x-2">
          <div className="h-8 w-8 rounded-full bg-secondary flex items-center justify-center">
            <User className="h-4 w-4" />
          </div>
          <div className="text-sm font-medium mr-4 hidden md:block">
            {user?.email || "Admin User"}
          </div>
          <Button variant="ghost" size="icon" onClick={logout} title="Logout">
            <LogOut className="h-5 w-5" />
          </Button>
        </div>
      </div>
    </div>
  );
}
