import type { QueryOptions } from "../api/types";

const TOGGLES: readonly { key: keyof QueryOptions; label: string }[] = [
  { key: "optimize", label: "Optimize" },
  { key: "cache", label: "Cache" },
  { key: "route", label: "Route" },
  { key: "strategy", label: "Strategy" },
  { key: "validate", label: "Validate" },
];

interface OptionTogglesProps {
  options: QueryOptions;
  onChange: (options: QueryOptions) => void;
}

export function OptionToggles({ options, onChange }: OptionTogglesProps) {
  return (
    <fieldset>
      <legend className="mb-2 text-sm font-medium">Pipeline stages</legend>
      <div className="flex flex-wrap gap-x-5 gap-y-2">
        {TOGGLES.map(({ key, label }) => (
          <label key={key} className="relative flex cursor-pointer items-center gap-2 text-sm">
            <input
              type="checkbox"
              role="switch"
              checked={options[key]}
              onChange={(event) => { onChange({ ...options, [key]: event.target.checked }); }}
              className="peer sr-only"
            />
            <span
              aria-hidden="true"
              className="relative h-5 w-9 rounded-full bg-slate-300 outline-offset-2 transition-colors peer-checked:bg-teal-700 peer-focus-visible:outline-2 peer-focus-visible:outline-teal-700 after:absolute after:top-0.5 after:left-0.5 after:size-4 after:rounded-full after:bg-white after:transition-transform peer-checked:after:translate-x-4"
            />
            {label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
