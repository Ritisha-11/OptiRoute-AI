const STEPS = [
  "Shortens your question if it can.",
  "Looks for a saved answer to the same question.",
  "If there isn't one, chooses the small or large model and how to ask it.",
  "Checks the new answer for obvious problems.",
  "Shows the time, model calls, tokens and estimated energy.",
];

export function HowItWorks() {
  return (
    <div>
      <h3 className="mb-3 font-semibold">How it works</h3>
      <ol className="list-decimal space-y-1 pl-5 text-sm text-slate-700">
        {STEPS.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
    </div>
  );
}
