export interface LabelledValue {
  label: string;
  value: string;
}

interface ValueListProps {
  items: readonly LabelledValue[];
}

export function ValueList({ items }: ValueListProps) {
  return (
    <dl className="space-y-1 text-sm">
      {items.map(({ label, value }) => (
        <div key={label} className="flex justify-between gap-4">
          <dt className="text-slate-600">{label}</dt>
          <dd className="min-w-0 text-right font-medium wrap-anywhere tabular-nums">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
