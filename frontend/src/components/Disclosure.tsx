import type { ReactNode } from "react";

interface DisclosureProps {
  summary: string;
  children: ReactNode;
}

export function Disclosure({ summary, children }: DisclosureProps) {
  return (
    <details>
      <summary className="cursor-pointer text-sm font-medium text-teal-800 hover:underline">
        {summary}
      </summary>
      <div className="mt-3">{children}</div>
    </details>
  );
}
