import type { ReactNode } from "react";

interface StageProps {
  title: string;
  outcome: string;
  children?: ReactNode;
}

/** Shows one line per step. Steps with more information can be opened. */
export function Stage({ title, outcome, children }: StageProps) {
  const heading = (
    <>
      <h3 className="text-sm font-semibold">{title}</h3>
      <p className="text-sm wrap-anywhere text-slate-700">{outcome}</p>
    </>
  );
  if (!children) return <li className="py-3">{heading}</li>;
  return (
    <li className="py-3">
      <details className="group">
        <summary className="flex cursor-pointer list-none items-center justify-between gap-4 [&::-webkit-details-marker]:hidden">
          <div className="min-w-0">{heading}</div>
          <span aria-hidden="true" className="shrink-0 text-sm text-teal-800">
            <span className="group-open:hidden">Details</span>
            <span className="hidden group-open:inline">Hide</span>
          </span>
        </summary>
        <div className="mt-3 space-y-3">{children}</div>
      </details>
    </li>
  );
}
