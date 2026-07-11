"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { signOut } from "firebase/auth";

import { clearStoredSession, getStoredSession } from "@/lib/auth";
import { verifyAccessToken } from "@/lib/api";
import { getFirebaseAuth } from "@/lib/firebase";
import type { StoredSession } from "@/types/auth";

type UseAuthResult = {
  session: StoredSession | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  refreshSession: () => Promise<StoredSession | null>;
  logout: () => Promise<void>;
};

export function useAuth(): UseAuthResult {
  const [session, setSession] = useState<StoredSession | null>(() =>
    getStoredSession()
  );
  const [isLoading, setIsLoading] = useState(() =>
    Boolean(getStoredSession()?.accessToken)
  );

  const refreshSession = useCallback(async () => {
    const existingSession = getStoredSession();

    if (!existingSession) {
      setSession(null);
      setIsLoading(false);
      return null;
    }

    try {
      await verifyAccessToken();
      setSession(existingSession);
      return existingSession;
    } catch {
      clearStoredSession();
      setSession(null);
      return null;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const logout = useCallback(async () => {
    clearStoredSession();
    setSession(null);

    try {
      const firebaseAuth = getFirebaseAuth();

      if (firebaseAuth) {
        await signOut(firebaseAuth);
      }
    } catch {
      // Ignore Firebase sign out errors so local session cleanup still succeeds.
    }
  }, []);

  useEffect(() => {
    if (!session?.accessToken) {
      return;
    }

    let isCancelled = false;

    const validateSession = async () => {
      try {
        await verifyAccessToken();
      } catch {
        clearStoredSession();
        if (!isCancelled) {
          setSession(null);
        }
      } finally {
        if (!isCancelled) {
          setIsLoading(false);
        }
      }
    };

    void validateSession();

    return () => {
      isCancelled = true;
    };
  }, [session?.accessToken]);

  return useMemo(
    () => ({
      session,
      isAuthenticated: Boolean(session?.accessToken),
      isLoading,
      refreshSession,
      logout,
    }),
    [isLoading, logout, refreshSession, session]
  );
}
