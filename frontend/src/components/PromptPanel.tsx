import { formatCount } from "../format";

interface PromptPanelProps {
  title: string;
  text: string;
  tokens: number;
}

export function PromptPanel({ title, text, tokens }: PromptPanelProps) {
  return (
    <div className="min-w-0 rounded-md bg-slate-100 p-3 text-sm">
      <p className="mb-1 flex flex-wrap justify-between gap-x-2 font-medium">
        <span>{title}</span>
        <span className="tabular-nums">{formatCount(tokens)} tokens</span>
      </p>
      <p className="max-h-60 overflow-y-auto wrap-anywhere whitespace-pre-wrap">{text}</p>
    </div>
  );
}
