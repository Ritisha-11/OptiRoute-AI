import { useElapsedSeconds } from "../hooks/useElapsedSeconds";

export function LoadingMessage() {
  const seconds = useElapsedSeconds();
  return (
    <div className="flex items-center gap-3 rounded-lg border border-slate-200 bg-white p-4 text-sm">
      <span
        aria-hidden="true"
        className="size-5 shrink-0 animate-spin rounded-full border-2 border-slate-300 border-t-teal-700 motion-reduce:animate-none"
      />
      <p role="status">Working on your answer. This can take 40 seconds or more.</p>
      <span className="ml-auto text-slate-600 tabular-nums">{seconds} s</span>
    </div>
  );
}
