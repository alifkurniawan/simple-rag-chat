import { FormEvent, useState, useRef, useEffect } from "react";
import { ChatMessage } from "@/lib/api";

type ChatRoomProps = {
  messages: ChatMessage[];
  prompt: string;
  isStreaming: boolean;
  onSendMessage: (message: string) => Promise<void>;
};

export default function ChatRoom({
  messages,
  prompt,
  isStreaming,
  onSendMessage,
}: ChatRoomProps) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto scroll to bottom when messages list changes
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isStreaming) return;
    
    const msg = input.trim();
    setInput("");
    await onSendMessage(msg);
  };

  return (
    <section className="flex min-h-0 flex-1 flex-col bg-slate-950">
      <div className="border-b border-white/10 px-6 py-4 flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold text-white">RAG Chat Room</h2>
          <p className="mt-1 text-xs text-slate-400">
            Ask questions about your uploaded PDF and TXT files.
          </p>
        </div>
      </div>

      {prompt && (
        <div className="border-b border-white/10 px-6 py-3 bg-white/5">
          <p className="text-[10px] uppercase tracking-[0.2em] text-slate-400 font-semibold">
            Active System Prompt
          </p>
          <p className="mt-1 text-xs text-slate-300 italic truncate" title={prompt}>
            "{prompt}"
          </p>
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 space-y-4 overflow-y-auto px-6 py-6 flex flex-col">
        {messages.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
            <div className="h-12 w-12 rounded-2xl bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400 mb-4 text-xl">
              💬
            </div>
            <h3 className="text-sm font-semibold text-white">Start a Conversation</h3>
            <p className="mt-1 text-xs text-slate-400 max-w-xs">
              Upload documents in the sidebar, or set a custom prompt, then start typing below to chat with the AI.
            </p>
          </div>
        ) : (
          messages.map((message, idx) => {
            const isUser = message.role === "user" || message.role === "human";
            const isSystem = message.role === "system";

            if (isSystem) {
              return (
                <div key={idx} className="self-center bg-slate-800/40 border border-white/5 rounded-xl px-4 py-2 text-center text-xs text-slate-400 max-w-md">
                  {message.content}
                </div>
              );
            }

            return (
              <article
                key={idx}
                className={`max-w-[80%] rounded-2xl p-4 border ${
                  isUser
                    ? "self-end bg-sky-600/10 border-sky-500/20 text-sky-100"
                    : "self-start bg-slate-900/60 border-white/10 text-slate-100"
                }`}
              >
                <div className="flex items-center gap-2 mb-2">
                  <span className={`text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded ${
                    isUser ? "bg-sky-500/20 text-sky-300" : "bg-purple-500/20 text-purple-300"
                  }`}>
                    {isUser ? "You" : "AI"}
                  </span>
                </div>
                <p className="whitespace-pre-wrap text-sm leading-6">
                  {message.content}
                </p>
              </article>
            );
          })
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="border-t border-white/10 p-6 bg-slate-950/80">
        <div className="flex gap-4">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isStreaming}
            placeholder={isStreaming ? "AI is generating..." : "Type your message..."}
            className="flex-1 rounded-xl border border-white/10 bg-slate-900 px-4 py-3 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-sky-400 disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={isStreaming || !input.trim()}
            className="rounded-xl bg-sky-500 hover:bg-sky-600 disabled:bg-slate-800 disabled:text-slate-600 px-6 py-3 text-sm font-semibold text-white transition disabled:cursor-not-allowed"
          >
            Send
          </button>
        </div>
      </form>
    </section>
  );
}

