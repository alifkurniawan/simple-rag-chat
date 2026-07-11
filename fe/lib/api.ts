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
