import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { AxiosError } from "axios";
import { useAuthStore } from "@/store/useAuthStore";
import {
  loginUser,
  registerUser,
  fetchCurrentUser,
  updateProfile,
  changePassword,
} from "@/services/authService";
import type { LoginRequest, RegisterRequest } from "@/services/authService";
import { useRouter } from "next/navigation";

interface ApiErrorResponse {
  detail?: string;
}

export const authKeys = {
  all: ["auth"] as const,
  me: () => [...authKeys.all, "me"] as const,
};

// ─── Current User Query ───────────────────────────────

export function useCurrentUser() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  return useQuery({
    queryKey: authKeys.me(),
    queryFn: fetchCurrentUser,
    enabled: isAuthenticated,
    staleTime: 5 * 60 * 1000, // 5 minutes
    retry: false,
  });
}

// ─── Login ────────────────────────────────────────────

export function useLogin() {
  const setAuth = useAuthStore((s) => s.setAuth);
  const router = useRouter();
  const qc = useQueryClient();

  return useMutation({
    mutationFn: (body: LoginRequest) => loginUser(body),
    onSuccess: (data) => {
      setAuth(data.access_token, {
        id: data.user.id,
        email: data.user.email,
        role: data.user.role,
      });
      qc.invalidateQueries({ queryKey: authKeys.me() });
      toast.success(`Welcome back, ${data.user.full_name || data.user.email}!`);
      router.push("/dashboard");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Invalid email or password. Please try again.");
    },
  });
}

// ─── Register ─────────────────────────────────────────

export function useRegister() {
  const setAuth = useAuthStore((s) => s.setAuth);
  const router = useRouter();

  return useMutation({
    mutationFn: (body: RegisterRequest) => registerUser(body),
    onSuccess: (data) => {
      setAuth(data.access_token, {
        id: data.user.id,
        email: data.user.email,
        role: data.user.role,
      });
      toast.success("Account created successfully! Welcome aboard.");
      router.push("/dashboard");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Registration failed. Please check your details.");
    },
  });
}

// ─── Logout ───────────────────────────────────────────

export function useLogout() {
  const logout = useAuthStore((s) => s.logout);
  const router = useRouter();
  const qc = useQueryClient();

  return () => {
    logout();
    qc.clear();
    toast.info("You have been signed out.");
    router.push("/login");
  };
}

// ─── Update Profile ───────────────────────────────────

export function useUpdateProfile() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: updateProfile,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: authKeys.me() });
      toast.success("Profile updated successfully.");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to update profile.");
    },
  });
}

// ─── Change Password ──────────────────────────────────

export function useChangePassword() {
  return useMutation({
    mutationFn: changePassword,
    onSuccess: () => {
      toast.success("Password changed successfully.");
    },
    onError: (err: AxiosError<ApiErrorResponse>) => {
      toast.error(err.response?.data?.detail || "Failed to change password.");
    },
  });
}
