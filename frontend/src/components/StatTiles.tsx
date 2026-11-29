import type { LabelledValue } from "./ValueList";

interface StatTilesProps {
  items: readonly LabelledValue[];
}

export function StatTiles({ items }: StatTilesProps) {
  return (
    <dl className="grid grid-cols-2 gap-2 sm:grid-cols-4">
      {items.map(({ label, value }) => (
        <div key={label} className="flex flex-col-reverse rounded-md bg-slate-100 px-3 py-2">
          <dt className="text-xs text-slate-600">{label}</dt>
          <dd className="text-lg font-semibold tabular-nums">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
