import { api } from "@/services/api";

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
  role?: string;
  department?: string;
  phone?: string;
}

export interface UserResponse {
  id: string;
  email: string;
  full_name: string;
  role: string;
  department?: string;
  phone?: string;
  is_active: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: UserResponse;
}

export async function loginUser(body: LoginRequest): Promise<TokenResponse> {
  const { data } = await api.post<TokenResponse>("/auth/login", body);
  return data;
}

export async function registerUser(body: RegisterRequest): Promise<TokenResponse> {
  const { data } = await api.post<TokenResponse>("/auth/register", body);
  return data;
}

export async function fetchCurrentUser(): Promise<UserResponse> {
  const { data } = await api.get<UserResponse>("/auth/me");
  return data;
}

export async function updateProfile(body: Partial<Pick<UserResponse, "full_name" | "phone" | "department">>): Promise<UserResponse> {
  const { data } = await api.patch<UserResponse>("/auth/me", body);
  return data;
}

export async function changePassword(body: { current_password: string; new_password: string }): Promise<{ message: string }> {
  const { data } = await api.post<{ message: string }>("/auth/change-password", body);
  return data;
}

export async function refreshToken(refreshToken: string): Promise<TokenResponse> {
  const { data } = await api.post<TokenResponse>("/auth/refresh", { refresh_token: refreshToken });
  return data;
}
