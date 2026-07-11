"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

type ProtectedRouteProps = {
  isAuthenticated: boolean;
  isLoading: boolean;
  children: React.ReactNode;
};

export default function ProtectedRoute({
  isAuthenticated,
  isLoading,
  children,
}: ProtectedRouteProps) {
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.replace("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-slate-200">
        <div className="rounded-2xl border border-white/10 bg-white/5 px-6 py-4 text-sm">
          Checking your session...
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return <>{children}</>;
}
