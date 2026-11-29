import type { ReactNode } from "react";

interface StageProps {
  title: string;
  outcome: string;
  children?: ReactNode;
}

export function Stage({ title, outcome, children }: StageProps) {
  return (
    <li className="space-y-3 border-l-2 border-teal-700 pl-4">
      <div>
        <h3 className="text-sm font-semibold">{title}</h3>
        <p className="text-sm wrap-anywhere text-slate-700">{outcome}</p>
      </div>
      {children}
    </li>
  );
}
