/** Client-side session guard: sends to the login when no token, or the token stopped working. */

import { useEffect } from "react";
import { useNavigate } from "@tanstack/react-router";

import { getToken, clearToken } from "./session";

export const useRequireAuth = (): void => {
  const navigate = useNavigate();

  useEffect(() => {
    if (!getToken()) {
      void navigate({ to: "/login" });
    }
  }, [navigate]);
};

/** A session refusal ends the session: the token expired or was revoked. */
export const isSessionError = (error: unknown): boolean => {
  const message = error instanceof Error ? error.message : "";
  return message.includes("Session expirée") || message.includes("Connectez-vous") || message.includes("Compte introuvable");
};

export const signOutToLogin = (navigate: ReturnType<typeof useNavigate>): void => {
  clearToken();
  void navigate({ to: "/login" });
};
