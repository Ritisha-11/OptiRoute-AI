import type { ApiError, ApiErrorKind } from "../api/errors";

const EXPLANATIONS: Record<ApiErrorKind, { title: string; hint: string }> = {
  invalid: {
    title: "Invalid request",
    hint: "Check that the prompt has 1 to 8000 characters, then run it again.",
  },
  unavailable: {
    title: "Model not available",
    hint: "Check that Ollama is running and that both models are installed.",
  },
  offline: {
    title: "Backend not running",
    hint: "Start the FastAPI backend, then run the prompt again.",
  },
  unexpected: {
    title: "Unexpected error",
    hint: "Check the backend log for details.",
  },
};

interface ErrorMessageProps {
  error: ApiError;
}

export function ErrorMessage({ error }: ErrorMessageProps) {
  const { title, hint } = EXPLANATIONS[error.kind];
  return (
    <div role="alert" className="rounded-lg border border-danger/50 bg-danger/10 p-4 text-sm text-danger">
      <p className="font-semibold">{title}</p>
      <p className="wrap-anywhere">{error.message}</p>
      <p className="mt-1">{hint}</p>
    </div>
  );
}
