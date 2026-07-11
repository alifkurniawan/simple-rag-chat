"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { signInWithPopup } from "firebase/auth";

import LoginButton from "@/components/auth/LoginButton";
import { hasStoredSession, saveStoredSession } from "@/lib/auth";
import { loginWithFirebaseToken } from "@/lib/api";
import {
  getFirebaseAuth,
  getGoogleProvider,
  missingFirebaseEnvVars,
} from "@/lib/firebase";

export default function LoginPage() {
  const router = useRouter();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const firebaseEnvError = useMemo(() => {
    if (missingFirebaseEnvVars.length === 0) {
      return null;
    }

    return `Missing Firebase environment variables: ${missingFirebaseEnvVars.join(", ")}`;
  }, []);

  useEffect(() => {
    if (hasStoredSession()) {
      router.replace("/");
    }
  }, [router]);

  const handleLogin = async () => {
    if (firebaseEnvError) {
      setErrorMessage(firebaseEnvError);
      return;
    }

    setIsSubmitting(true);
    setErrorMessage(null);

    try {
      const firebaseAuth = getFirebaseAuth();
      const googleProvider = getGoogleProvider();

      if (!firebaseAuth || !googleProvider) {
        throw new Error("Firebase is not ready. Please check the environment configuration.");
      }

      const credential = await signInWithPopup(firebaseAuth, googleProvider);
      const firebaseIdToken = await credential.user.getIdToken();
      const backendSession = await loginWithFirebaseToken(firebaseIdToken);

      saveStoredSession({
        accessToken: backendSession.access_token,
        expiresIn: backendSession.expires_in,
        user: {
          name: credential.user.displayName || credential.user.email || "User",
          email: credential.user.email || "",
          photoURL: credential.user.photoURL,
        },
      });

      router.replace("/");
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Sign-in failed. Please try again.";
      setErrorMessage(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-[radial-gradient(circle_at_top,_#0f172a,_#020617_55%)] px-4 py-12">
      <section className="w-full max-w-md rounded-3xl border border-white/10 bg-slate-900/80 p-8 shadow-2xl shadow-slate-950/40 backdrop-blur">
        <div>
          <p className="text-sm uppercase tracking-[0.35em] text-sky-300">
            Simple Chat RAG
          </p>
          <h1 className="mt-4 text-3xl font-semibold text-white">
            Sign in to access your chat workspace
          </h1>
          <p className="mt-3 text-sm leading-6 text-slate-400">
            Use your Google account to access the main page, sidebar prompt,
            file upload, and chat room.
          </p>
        </div>

        <div className="mt-8 space-y-4">
          <LoginButton disabled={isSubmitting} onClick={() => void handleLogin()} />

          {errorMessage ? (
            <div className="rounded-2xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
              {errorMessage}
            </div>
          ) : null}

          <div className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-xs leading-6 text-slate-400">
            Make sure Google Sign-In is enabled in Firebase Console and the
            frontend points to the correct backend API through
            `NEXT_PUBLIC_API_BASE_URL`.
          </div>
        </div>
      </section>
    </main>
  );
}
