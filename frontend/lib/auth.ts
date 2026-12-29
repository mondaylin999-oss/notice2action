import { api } from "@/lib/api";
import type { User } from "@/types";

export function saveToken(token: string) {
  localStorage.setItem("n2a_token", token);
}

export function clearToken() {
  localStorage.removeItem("n2a_token");
}

export function getStoredToken() {
  return localStorage.getItem("n2a_token");
}

export async function fetchCurrentUser(): Promise<User> {
  return api<User>("/api/auth/me");
}
