import { type SyntheticEvent, useState } from "react";

import { MAX_PROMPT_LENGTH } from "../api/client";
import type { QueryOptions, QueryRequest } from "../api/types";
import { formatCount } from "../format";
import { Card } from "./Card";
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
  isRunning: boolean;
  onRun: (query: QueryRequest) => void;
}

export function QueryForm({ isRunning, onRun }: QueryFormProps) {
  const [prompt, setPrompt] = useState("");
  const [options, setOptions] = useState(ALL_STAGES_ON);
  const canRun = !isRunning && prompt.trim() !== "";

  function handleSubmit(event: SyntheticEvent): void {
    event.preventDefault();
    if (canRun) onRun({ prompt, options });
  }

  return (
    <Card title="Prompt">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <textarea
            aria-label="Prompt"
            value={prompt}
            onChange={(event) => { setPrompt(event.target.value); }}
            maxLength={MAX_PROMPT_LENGTH}
            rows={5}
            placeholder="Type a prompt or pick an example below"
            className="w-full resize-y rounded-md border border-slate-300 p-3 text-base focus:outline-2 focus:outline-teal-700"
          />
          <p className="text-right text-xs text-slate-600 tabular-nums">
            {formatCount(prompt.length)} / {formatCount(MAX_PROMPT_LENGTH)} characters
          </p>
        </div>
        <OptionToggles options={options} onChange={setOptions} />
        <button
          type="submit"
          disabled={!canRun}
          className="w-full cursor-pointer rounded-md bg-teal-700 px-6 py-2 font-medium text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-600 sm:w-auto"
        >
          {isRunning ? "Running" : "Run"}
        </button>
        <ExamplePrompts onSelect={setPrompt} />
      </form>
    </Card>
  );
}
