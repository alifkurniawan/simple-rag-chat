"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";

import ProtectedRoute from "@/components/auth/ProtectedRoute";
import ChatRoom from "@/components/layout/ChatRoom";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import { useAuth } from "@/hooks/useAuth";
import type { ChatMessage } from "@/types/chat";

export default function Home() {
  const router = useRouter();
  const { session, isAuthenticated, isLoading, logout } = useAuth();
  const [prompt, setPrompt] = useState("");
  const [selectedFileName, setSelectedFileName] = useState<string | null>(null);
  const [isLoggingOut, setIsLoggingOut] = useState(false);

  const messages = useMemo<ChatMessage[]>(
    () => [
      {
        id: "system-welcome",
        role: "system",
        content:
          "Your session is active. This page is ready for the next stage of chat and RAG development.",
        timestamp: "Now",
      },
      {
        id: "assistant-guide",
        role: "assistant",
        content:
          "Write a prompt in the sidebar and upload a file to prepare the next chat workflow integration.",
        timestamp: "Now",
      },
    ],
    []
  );

  const handleLogout = async () => {
    setIsLoggingOut(true);

    try {
      await logout();
      router.replace("/login");
    } finally {
      setIsLoggingOut(false);
    }
  };

  return (
    <ProtectedRoute isAuthenticated={isAuthenticated} isLoading={isLoading}>
      {session ? (
        <main className="flex min-h-screen bg-slate-950 text-slate-100">
          <div className="flex min-h-screen w-full flex-col">
            <Header user={session.user} />

            <div className="flex min-h-0 flex-1 flex-col lg:flex-row">
              <Sidebar
                prompt={prompt}
                selectedFileName={selectedFileName}
                isLoggingOut={isLoggingOut}
                onPromptChange={setPrompt}
                onFileChange={(file) => setSelectedFileName(file?.name ?? null)}
                onLogout={handleLogout}
              />

              <ChatRoom
                messages={messages}
                prompt={prompt}
                selectedFileName={selectedFileName}
              />
            </div>
          </div>
        </main>
      ) : null}
    </ProtectedRoute>
  );
}
