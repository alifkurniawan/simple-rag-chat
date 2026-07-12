"use client";

import { ChangeEvent } from "react";
import { DocumentInfo } from "@/lib/api";

type SidebarProps = {
  prompt: string;
  selectedFile: File | null;
  isLoggingOut: boolean;
  isSavingPrompt: boolean;
  isUploadingFile: boolean;
  uploadedDocuments: DocumentInfo[];
  isLoadingDocuments: boolean;
  onPromptChange: (value: string) => void;
  onFileChange: (file: File | null) => void;
  onSavePrompt: () => Promise<void>;
  onUploadFile: () => Promise<void>;
  onLogout: () => Promise<void>;
};

export default function Sidebar({
  prompt,
  selectedFile,
  isLoggingOut,
  isSavingPrompt,
  isUploadingFile,
  uploadedDocuments,
  isLoadingDocuments,
  onPromptChange,
  onFileChange,
  onSavePrompt,
  onUploadFile,
  onLogout,
}: SidebarProps) {
  const handleFileInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null;
    onFileChange(file);
  };

  return (
    <aside className="flex h-full w-full max-w-sm flex-col gap-6 border-r border-white/10 bg-slate-900/80 p-6 overflow-y-auto">
      {/* Prompt Management Section */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-4 flex flex-col gap-3">
        <div>
          <h2 className="text-sm font-semibold text-white">System Prompt</h2>
          <p className="mt-1 text-xs text-slate-400">
            Set custom instructions for the RAG assistant.
          </p>
        </div>
        <textarea
          value={prompt}
          onChange={(event) => onPromptChange(event.target.value)}
          placeholder="Example: You are a helpful assistant..."
          className="min-h-32 w-full rounded-xl border border-white/10 bg-slate-950 px-4 py-3 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-sky-400"
        />
        <button
          type="button"
          onClick={onSavePrompt}
          disabled={isSavingPrompt || !prompt.trim()}
          className="w-full rounded-xl bg-sky-500 hover:bg-sky-600 px-4 py-2 text-sm font-semibold text-white transition disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isSavingPrompt ? "Saving..." : "Save System Prompt"}
        </button>
      </div>

      {/* Document Upload Section */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-4 flex flex-col gap-3">
        <div>
          <h2 className="text-sm font-semibold text-white">Upload Documents</h2>
          <p className="mt-1 text-xs text-slate-400">
            Upload PDF or TXT files to feed knowledge into the RAG system.
          </p>
        </div>

        <label className="flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/20 bg-slate-950 px-4 py-6 text-center text-sm text-slate-300 transition hover:border-sky-400 hover:text-sky-200">
          <span>Select File</span>
          <span className="mt-2 text-xs text-slate-500">
            PDF or TXT
          </span>
          <input type="file" accept=".pdf,.txt" className="hidden" onChange={handleFileInputChange} />
        </label>

        {selectedFile && (
          <div className="flex flex-col gap-2">
            <p className="text-xs text-slate-300 truncate">
              Selected: <span className="font-semibold text-white">{selectedFile.name}</span>
            </p>
            <button
              type="button"
              onClick={onUploadFile}
              disabled={isUploadingFile}
              className="w-full rounded-xl bg-emerald-500 hover:bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition disabled:cursor-not-allowed disabled:opacity-50"
            >
              {isUploadingFile ? "Uploading..." : "Upload to Vector DB"}
            </button>
          </div>
        )}
      </div>

      {/* Documents List */}
      <div className="rounded-2xl border border-white/10 bg-white/5 p-4 flex flex-col gap-3">
        <h2 className="text-sm font-semibold text-white">Indexed Documents</h2>
        {isLoadingDocuments ? (
          <p className="text-xs text-slate-500">Loading documents...</p>
        ) : uploadedDocuments.length === 0 ? (
          <p className="text-xs text-slate-500">No documents indexed yet.</p>
        ) : (
          <div className="max-h-40 overflow-y-auto space-y-2 pr-1">
            {uploadedDocuments.map((doc, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between gap-2 rounded-lg bg-slate-950 p-2 text-xs border border-white/5"
              >
                <span className="text-slate-300 truncate font-mono flex-1" title={doc.filename}>
                  {doc.filename}
                </span>
                <span className="rounded bg-sky-500/10 px-1.5 py-0.5 text-[10px] text-sky-400 font-semibold">
                  {doc.chunk_count} chunks
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      <button
        type="button"
        onClick={() => void onLogout()}
        disabled={isLoggingOut}
        className="mt-auto rounded-xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm font-semibold text-rose-200 transition hover:bg-rose-500/20 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {isLoggingOut ? "Logging out..." : "Logout"}
      </button>
    </aside>
  );
}

