import { EXAMPLE_PROMPTS } from "../examples";

interface ExamplePromptsProps {
  onSelect: (prompt: string) => void;
}

export function ExamplePrompts({ onSelect }: ExamplePromptsProps) {
  return (
    <div>
      <p className="mb-2 text-sm font-medium">Or choose an example</p>
      <div className="grid grid-cols-2 gap-2 md:grid-cols-1">
        {EXAMPLE_PROMPTS.map(({ label, hint, prompt }) => (
          <button
            key={label}
            type="button"
            onClick={() => { onSelect(prompt); }}
            className="cursor-pointer rounded-md border border-slate-300 px-3 py-2 text-left text-sm hover:border-teal-700 hover:bg-teal-50"
          >
            <span className="block font-medium">{label}</span>
            <span className="hidden text-xs text-slate-600 md:block">{hint}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
