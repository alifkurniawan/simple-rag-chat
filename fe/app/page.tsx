"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import ProtectedRoute from "@/components/auth/ProtectedRoute";
import ChatRoom from "@/components/layout/ChatRoom";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import { useAuth } from "@/hooks/useAuth";
import {
  getPrompt,
  updatePrompt,
  getDocuments,
  uploadDocument,
  getChatHistory,
  streamChat,
  DocumentInfo,
  ChatMessage,
} from "@/lib/api";

export default function Home() {
  const router = useRouter();
  const { session, isAuthenticated, isLoading, logout } = useAuth();
  
  const [prompt, setPrompt] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedDocuments, setUploadedDocuments] = useState<DocumentInfo[]>([]);
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(false);
  const [isSavingPrompt, setIsSavingPrompt] = useState(false);
  const [isUploadingFile, setIsUploadingFile] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isLoggingOut, setIsLoggingOut] = useState(false);

  // Fetch initial data once user is authenticated
  useEffect(() => {
    if (session) {
      fetchPrompt();
      fetchDocuments();
      fetchChatHistory();
    }
  }, [session]);

  const fetchPrompt = async () => {
    try {
      const res = await getPrompt();
      setPrompt(res.prompt);
    } catch (e) {
      console.error("Failed to fetch prompt", e);
    }
  };

  const fetchDocuments = async () => {
    setIsLoadingDocuments(true);
    try {
      const res = await getDocuments();
      setUploadedDocuments(res.documents || []);
    } catch (e) {
      console.error("Failed to fetch documents", e);
    } finally {
      setIsLoadingDocuments(false);
    }
  };

  const fetchChatHistory = async () => {
    try {
      const res = await getChatHistory();
      setMessages(res.chat_history || []);
    } catch (e) {
      console.error("Failed to fetch chat history", e);
    }
  };

  const handleSavePrompt = async () => {
    setIsSavingPrompt(true);
    try {
      await updatePrompt(prompt);
      alert("System prompt updated successfully!");
    } catch (e: any) {
      alert("Failed to update prompt: " + e.message);
    } finally {
      setIsSavingPrompt(false);
    }
  };

  const handleUploadFile = async () => {
    if (!selectedFile) return;
    setIsUploadingFile(true);
    try {
      await uploadDocument(selectedFile);
      setSelectedFile(null);
      await fetchDocuments();
      alert("Document uploaded and split into vectors successfully!");
    } catch (e: any) {
      alert("Failed to upload document: " + e.message);
    } finally {
      setIsUploadingFile(false);
    }
  };

  const handleSendMessage = async (content: string) => {
    if (isStreaming) return;
    
    // Add user message
    const userMsg: ChatMessage = { role: "human", content };
    setMessages((prev) => [...prev, userMsg]);
    
    // Add temporary empty assistant message
    setMessages((prev) => [...prev, { role: "ai", content: "" }]);
    setIsStreaming(true);

    let accumulated = "";
    await streamChat(content, {
      onToken: (token) => {
        accumulated += token;
        setMessages((prev) => {
          const next = [...prev];
          if (next.length > 0) {
            next[next.length - 1] = {
              role: "ai",
              content: accumulated,
            };
          }
          return next;
        });
      },
      onDone: () => {
        setIsStreaming(false);
      },
      onError: (err) => {
        setIsStreaming(false);
        setMessages((prev) => [
          ...prev,
          { role: "system", content: `Error: ${err}` },
        ]);
      },
    });
  };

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
                selectedFile={selectedFile}
                isLoggingOut={isLoggingOut}
                isSavingPrompt={isSavingPrompt}
                isUploadingFile={isUploadingFile}
                uploadedDocuments={uploadedDocuments}
                isLoadingDocuments={isLoadingDocuments}
                onPromptChange={setPrompt}
                onFileChange={setSelectedFile}
                onSavePrompt={handleSavePrompt}
                onUploadFile={handleUploadFile}
                onLogout={handleLogout}
              />

              <ChatRoom
                messages={messages}
                prompt={prompt}
                isStreaming={isStreaming}
                onSendMessage={handleSendMessage}
              />
            </div>
          </div>
        </main>
      ) : null}
    </ProtectedRoute>
  );
}

