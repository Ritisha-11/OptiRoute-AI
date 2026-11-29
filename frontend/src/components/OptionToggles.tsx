import { useId } from "react";

import type { QueryOptions } from "../api/types";

const TOGGLES: readonly { key: keyof QueryOptions; label: string; description: string }[] = [
  { key: "optimize", label: "Prompt optimizer", description: "Removes unnecessary words" },
  { key: "cache", label: "Semantic cache", description: "Reuses answers to matching questions" },
  { key: "route", label: "Router", description: "Chooses the small or large model" },
  { key: "strategy", label: "Prompt strategy", description: "Chooses how to ask the model" },
  { key: "validate", label: "Answer validator", description: "Looks for obvious problems" },
];

interface OptionTogglesProps {
  options: QueryOptions;
  onChange: (options: QueryOptions) => void;
}

export function OptionToggles({ options, onChange }: OptionTogglesProps) {
  const id = useId();
  return (
    <fieldset>
      <legend className="sr-only">Steps to use</legend>
      <div className="grid gap-3 sm:grid-cols-2 md:grid-cols-1">
        {TOGGLES.map(({ key, label, description }) => (
          <div key={key}>
            <label className="relative flex cursor-pointer items-center gap-2 text-sm font-medium">
              <input
                type="checkbox"
                role="switch"
                aria-describedby={`${id}-${key}`}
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
            <p id={`${id}-${key}`} className="pl-11 text-xs text-slate-600">
              {description}
            </p>
          </div>
        ))}
      </div>
    </fieldset>
  );
}
