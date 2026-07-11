import Image from "next/image";
import type { SessionUser } from "@/types/auth";

type HeaderProps = {
  user: SessionUser;
};

export default function Header({ user }: HeaderProps) {
  const fallbackName = user.name || user.email || "User";
  const initials = fallbackName
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <header className="flex items-center justify-between border-b border-white/10 bg-slate-900/90 px-6 py-4 backdrop-blur">
      <div>
        <p className="text-xs uppercase tracking-[0.3em] text-sky-300">
          Simple Chat RAG
        </p>
        <h1 className="mt-1 text-lg font-semibold text-white">
          Chat workspace
        </h1>
      </div>

      <div className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 px-3 py-2">
        {user.photoURL ? (
          <Image
            src={user.photoURL}
            alt={fallbackName}
            width={40}
            height={40}
            className="h-10 w-10 rounded-full border border-white/10 object-cover"
            unoptimized
          />
        ) : (
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-sky-500 font-semibold text-slate-950">
            {initials}
          </div>
        )}

        <div className="text-right">
          <p className="text-sm font-medium text-white">{fallbackName}</p>
          <p className="text-xs text-slate-400">{user.email}</p>
        </div>
      </div>
    </header>
  );
}
