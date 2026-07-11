"use client";

import { ChangeEvent } from "react";

type SidebarProps = {
  prompt: string;
  selectedFileName: string | null;
  isLoggingOut: boolean;
  onPromptChange: (value: string) => void;
  onFileChange: (file: File | null) => void;
  onLogout: () => Promise<void>;
};

export default function Sidebar({
  prompt,
  selectedFileName,
  isLoggingOut,
  onPromptChange,
  onFileChange,
  onLogout,
}: SidebarProps) {
  const handleFileInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null;
    onFileChange(file);
  };

  return (
    <aside className="flex h-full w-full max-w-sm flex-col gap-6 border-r border-white/10 bg-slate-900/80 p-6">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
        <h2 className="text-sm font-semibold text-white">Prompt</h2>
        <p className="mt-1 text-xs text-slate-400">
          Write the instruction or question you want to process.
        </p>
        <textarea
          value={prompt}
          onChange={(event) => onPromptChange(event.target.value)}
          placeholder="Example: summarize the contents of the file I uploaded"
          className="mt-4 min-h-40 w-full rounded-xl border border-white/10 bg-slate-950 px-4 py-3 text-sm text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-sky-400"
        />
      </div>

      <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
        <h2 className="text-sm font-semibold text-white">Upload File</h2>
        <p className="mt-1 text-xs text-slate-400">
          Select one file to prepare for the next chat workflow.
        </p>

        <label className="mt-4 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/20 bg-slate-950 px-4 py-6 text-center text-sm text-slate-300 transition hover:border-sky-400 hover:text-sky-200">
          <span>Select File</span>
          <span className="mt-2 text-xs text-slate-500">
            PDF, TXT, DOCX, CSV, or another relevant file
          </span>
          <input type="file" className="hidden" onChange={handleFileInputChange} />
        </label>

        <p className="mt-3 text-xs text-slate-400">
          {selectedFileName ? `Selected file: ${selectedFileName}` : "No file selected yet."}
        </p>
      </div>

      <button
        type="button"
        onClick={() => void onLogout()}
        disabled={isLoggingOut}
        className="mt-auto rounded-xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm font-semibold text-rose-200 transition hover:bg-rose-500/20 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {isLoggingOut ? "Logout..." : "Logout"}
      </button>
    </aside>
  );
}
