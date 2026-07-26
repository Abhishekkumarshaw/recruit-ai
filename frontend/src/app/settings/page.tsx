"use client";

import { useAuthStore } from "@/store/useAuthStore";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { User, Shield, Building2 } from "lucide-react";

export default function SettingsPage() {
  const { user } = useAuthStore();

  return (
    <div className="space-y-6 max-w-4xl mx-auto pb-12">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Account & Security Settings</h1>
        <p className="text-sm text-muted-foreground">Manage your recruiter profile and multi-tenant organization preferences.</p>
      </div>

      {/* User Profile */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <User className="h-5 w-5 text-primary" /> User Profile
          </CardTitle>
          <CardDescription>Your personal account details and permissions.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>Email Address</Label>
              <Input value={user?.email || "admin@recruitai.com"} disabled />
            </div>
            <div className="space-y-2">
              <Label>User Role</Label>
              <div className="flex items-center gap-2 pt-2">
                <Shield className="h-4 w-4 text-emerald-500" />
                <span className="font-semibold text-sm capitalize">{user?.role || "Admin"}</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Organization */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <Building2 className="h-5 w-5 text-violet-500" /> Organization Settings
          </CardTitle>
          <CardDescription>Multi-tenancy workspace preferences.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label>Organization Name</Label>
            <Input defaultValue="Enterprise Tech Corp" />
          </div>
          <div className="flex justify-end">
            <Button size="sm">Save Changes</Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
