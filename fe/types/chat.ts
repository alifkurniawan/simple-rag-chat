export type ChatMessageRole = "assistant" | "system" | "user";

export type ChatMessage = {
  id: string;
  role: ChatMessageRole;
  content: string;
  timestamp: string;
};
