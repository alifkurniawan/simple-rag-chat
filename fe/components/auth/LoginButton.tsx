"use client";

type LoginButtonProps = {
  disabled?: boolean;
  onClick: () => void;
};

export default function LoginButton({
  disabled = false,
  onClick,
}: LoginButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className="inline-flex w-full items-center justify-center rounded-xl bg-sky-500 px-4 py-3 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:bg-slate-500 disabled:text-slate-200"
    >
      {disabled ? "Signing in..." : "Continue with Google"}
    </button>
  );
}
