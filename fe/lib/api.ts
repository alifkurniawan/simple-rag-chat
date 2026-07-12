import { getStoredSession } from "@/lib/auth";
import type {
  BackendLoginResponse,
  VerifyTokenResponse,
} from "@/types/auth";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

type RequestOptions = RequestInit & {
  authenticated?: boolean;
};

async function apiRequest<T>(path: string, options: RequestOptions = {}) {
  const { authenticated = false, headers, ...restOptions } = options;
  const requestHeaders = new Headers(headers);

  if (!requestHeaders.has("Content-Type") && !(restOptions.body instanceof FormData)) {
    requestHeaders.set("Content-Type", "application/json");
  }

  if (authenticated) {
    const session = getStoredSession();
    if (session?.accessToken) {
      requestHeaders.set("Authorization", `Bearer ${session.accessToken}`);
    }
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...restOptions,
    headers: requestHeaders,
  });

  const responseText = await response.text();
  let responseData: unknown = null;

  if (responseText) {
    try {
      responseData = JSON.parse(responseText);
    } catch {
      responseData = { message: responseText };
    }
  }

  if (!response.ok) {
    const errorMessage =
      (responseData as { detail?: string; message?: string } | null)?.detail ||
      (responseData as { detail?: string; message?: string } | null)?.message ||
      "An error occurred while contacting the backend.";
    throw new Error(errorMessage);
  }

  return responseData as T;
}

export function loginWithFirebaseToken(firebaseIdToken: string) {
  return apiRequest<BackendLoginResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({
      firebase_id_token: firebaseIdToken,
    }),
  });
}

export function verifyAccessToken() {
  return apiRequest<VerifyTokenResponse>("/auth/verify-token", {
    method: "GET",
    authenticated: true,
  });
}

// =============================================================================
// Prompt Service
// =============================================================================

export interface PromptResponse {
  prompt: string;
}

export interface UpdatePromptResponse {
  message: string;
}

export function getPrompt() {
  return apiRequest<PromptResponse>("/prompt", {
    method: "GET",
    authenticated: true,
  });
}

export function updatePrompt(prompt: string) {
  return apiRequest<UpdatePromptResponse>("/prompt", {
    method: "POST",
    authenticated: true,
    body: JSON.stringify({ prompt }),
  });
}

// =============================================================================
// Document Service
// =============================================================================

export interface DocumentInfo {
  filename: string;
  chunk_count: number;
}

export interface DocumentListResponse {
  documents: DocumentInfo[];
  total: number;
}

export interface UploadDocumentResponse {
  message: string;
  filename: string;
  chunk_count: number;
}

export function getDocuments() {
  return apiRequest<DocumentListResponse>("/rag-documents", {
    method: "GET",
    authenticated: true,
  });
}

export function uploadDocument(file: File) {
  const formData = new FormData();
  formData.append("file", file);

  return apiRequest<UploadDocumentResponse>("/rag-documents", {
    method: "POST",
    authenticated: true,
    body: formData,
  });
}

// =============================================================================
// Chat Service
// =============================================================================

export interface ChatMessage {
  id?: string;
  role: "human" | "ai" | "system" | "user" | "assistant";
  content: string;
  timestamp?: string;
}

export interface ChatHistoryResponse {
  session_id: string;
  chat_history: ChatMessage[];
  summary: string;
}

export function getChatHistory() {
  return apiRequest<ChatHistoryResponse>("/chats", {
    method: "GET",
    authenticated: true,
  });
}

interface StreamChunk {
  data: string;
  type: "start" | "stream" | "done" | "error";
}

export async function streamChat(
  message: string,
  callbacks: {
    onStart?: () => void;
    onToken?: (token: string) => void;
    onDone?: () => void;
    onError?: (error: string) => void;
  }
) {
  const session = getStoredSession();
  const token = session?.accessToken;
  const baseUrl =
    process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ||
    "http://localhost:8000";

  try {
    const response = await fetch(`${baseUrl}/chats`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify({ message }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      let errorMsg = errorText;
      try {
        const parsed = JSON.parse(errorText);
        errorMsg = parsed.detail || parsed.message || errorText;
      } catch {
        // Fallback to raw text
      }
      callbacks.onError?.(errorMsg || "Failed to start chat session");
      return;
    }

    const reader = response.body?.getReader();
    if (!reader) {
      callbacks.onError?.("No response stream available.");
      return;
    }

    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      // Keep last incomplete line in buffer
      buffer = lines.pop() || "";

      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        if (trimmed.startsWith("data:")) {
          const dataStr = trimmed.slice(5).trim();
          try {
            const parsed = JSON.parse(dataStr) as StreamChunk;
            if (parsed.type === "start") {
              callbacks.onStart?.();
            } else if (parsed.type === "stream") {
              callbacks.onToken?.(parsed.data);
            } else if (parsed.type === "done") {
              callbacks.onDone?.();
            } else if (parsed.type === "error") {
              callbacks.onError?.(parsed.data);
            }
          } catch (e) {
            // Ignore parse errors on half-filled SSE data frames
          }
        }
      }
    }
  } catch (err: any) {
    callbacks.onError?.(err.message || "A network error occurred while streaming.");
  }
}

