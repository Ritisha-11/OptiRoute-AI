import type { ReactNode } from "react";

interface CardProps {
  title: string;
  children: ReactNode;
}

/**
 * Fills its block on wide screens and scrolls if its content does not fit.
 * `relative` keeps visually hidden text inside the scrolling area.
 */
export function Card({ title, children }: CardProps) {
  return (
    <section className="relative flex min-w-0 flex-col rounded-lg border border-line bg-panel p-4 md:min-h-0 md:overflow-y-auto">
      <h2 className="mb-3 text-base font-semibold">{title}</h2>
      {children}
    </section>
  );
}
