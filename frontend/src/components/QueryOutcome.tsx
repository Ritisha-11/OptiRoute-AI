import type { QueryState } from "../hooks/useQueryRunner";
import { Answer } from "./Answer";
import { ErrorMessage } from "./ErrorMessage";
import { LoadingMessage } from "./LoadingMessage";
import { Pipeline } from "./Pipeline";

interface QueryOutcomeProps {
  state: QueryState;
}

export function QueryOutcome({ state }: QueryOutcomeProps) {
  switch (state.status) {
    case "idle":
      return null;
    case "loading":
      return <LoadingMessage />;
    case "error":
      return <ErrorMessage error={state.error} />;
    case "success":
      return (
        <>
          <Answer response={state.response} />
          <Pipeline response={state.response} options={state.options} />
        </>
      );
  }
}
