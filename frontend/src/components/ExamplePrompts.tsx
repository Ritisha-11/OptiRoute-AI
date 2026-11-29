import { EXAMPLE_PROMPTS } from "../examples";

interface ExamplePromptsProps {
  onSelect: (prompt: string) => void;
}

export function ExamplePrompts({ onSelect }: ExamplePromptsProps) {
  return (
    <div className="grid grid-cols-2 gap-2 md:grid-cols-1">
      {EXAMPLE_PROMPTS.map(({ label, hint, prompt }) => (
        <button
          key={label}
          type="button"
          onClick={() => { onSelect(prompt); }}
          className="cursor-pointer rounded-md border border-edge px-3 py-2 text-left text-sm hover:border-accent hover:bg-raised"
        >
          <span className="block font-medium">{label}</span>
          <span className="hidden text-xs text-muted md:block">{hint}</span>
        </button>
      ))}
    </div>
  );
}
