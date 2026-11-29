import { type ReactNode, type SyntheticEvent, useState } from "react";

import { MAX_PROMPT_LENGTH } from "../api/client";
import type { QueryOptions, QueryRequest } from "../api/types";
import { formatCount } from "../format";
import { Card } from "./Card";
import { Disclosure } from "./Disclosure";
import { ExamplePrompts } from "./ExamplePrompts";
import { OptionToggles } from "./OptionToggles";

const ALL_STAGES_ON: QueryOptions = {
  optimize: true,
  cache: true,
  route: true,
  strategy: true,
  validate: true,
};

interface QueryFormProps {
  /** Goes between the two blocks. */
  divider: ReactNode;
  isRunning: boolean;
  onRun: (query: QueryRequest) => void;
}

export function QueryForm({ divider, isRunning, onRun }: QueryFormProps) {
  const [prompt, setPrompt] = useState("");
  const [options, setOptions] = useState(ALL_STAGES_ON);
  const canRun = !isRunning && prompt.trim() !== "";

  function handleSubmit(event: SyntheticEvent): void {
    event.preventDefault();
    if (canRun) onRun({ prompt, options });
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="grid min-w-0 gap-4 md:min-h-0 md:grid-rows-[var(--top)_1rem_minmax(0,1fr)] md:gap-0"
    >
      <Card title="Ask a question">
        <textarea
          aria-label="Question"
          value={prompt}
          onChange={(event) => { setPrompt(event.target.value); }}
          maxLength={MAX_PROMPT_LENGTH}
          rows={3}
          placeholder="Type your question here"
          className="min-h-20 w-full flex-1 resize-none rounded-md border border-edge bg-page p-3 text-base placeholder:text-muted focus:outline-2 focus:outline-accent"
        />
        <p className="mb-2 text-right text-xs text-muted tabular-nums">
          {formatCount(prompt.length)} / {formatCount(MAX_PROMPT_LENGTH)} characters
        </p>
        <button
          type="submit"
          disabled={!canRun}
          className="w-full shrink-0 cursor-pointer rounded-md bg-accent px-6 py-2 font-semibold text-page hover:bg-accent-hover disabled:cursor-not-allowed disabled:bg-raised disabled:text-muted"
        >
          {isRunning ? "Working" : "Ask"}
        </button>
      </Card>
      {divider}
      <Card title="Examples and settings">
        <div className="space-y-4">
          <ExamplePrompts onSelect={setPrompt} />
          <Disclosure summary="Settings: turn steps on or off">
            <OptionToggles options={options} onChange={setOptions} />
          </Disclosure>
        </div>
      </Card>
    </form>
  );
}
