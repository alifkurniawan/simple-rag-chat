import type { ChatMessage } from "@/types/chat";

type ChatRoomProps = {
  messages: ChatMessage[];
  prompt: string;
  selectedFileName: string | null;
};

export default function ChatRoom({
  messages,
  prompt,
  selectedFileName,
}: ChatRoomProps) {
  return (
    <section className="flex min-h-0 flex-1 flex-col bg-slate-950">
      <div className="border-b border-white/10 px-6 py-4">
        <h2 className="text-base font-semibold text-white">Chat Room</h2>
        <p className="mt-1 text-sm text-slate-400">
          This area is ready for conversation and file-processing integration.
        </p>
      </div>

      <div className="grid gap-4 border-b border-white/10 px-6 py-4 lg:grid-cols-2">
        <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-400">
            Active Prompt
          </p>
          <p className="mt-2 text-sm text-slate-200">
            {prompt || "No prompt has been written yet."}
          </p>
        </div>

        <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-400">
            Active File
          </p>
          <p className="mt-2 text-sm text-slate-200">
            {selectedFileName || "No file has been selected yet."}
          </p>
        </div>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto px-6 py-6">
        {messages.map((message) => (
          <article
            key={message.id}
            className="rounded-2xl border border-white/10 bg-white/5 p-4"
          >
            <div className="flex items-center justify-between gap-3">
              <span className="rounded-full bg-sky-500/20 px-2.5 py-1 text-xs font-medium uppercase tracking-[0.2em] text-sky-200">
                {message.role}
              </span>
              <time className="text-xs text-slate-500">{message.timestamp}</time>
            </div>
            <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-200">
              {message.content}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}
