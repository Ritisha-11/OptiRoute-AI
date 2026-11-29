export type ApiErrorKind = "invalid" | "unavailable" | "offline" | "unexpected";

export class ApiError extends Error {
  readonly kind: ApiErrorKind;

  constructor(kind: ApiErrorKind, message: string) {
    super(message);
    this.name = "ApiError";
    this.kind = kind;
  }
}

export function offlineError(): ApiError {
  return new ApiError("offline", "No response from the backend at http://localhost:8000.");
}

export function errorFromStatus(status: number, detail: string | null): ApiError {
  switch (status) {
    case 422:
      return new ApiError("invalid", detail ?? "The backend rejected the request as invalid.");
    case 503:
      return new ApiError("unavailable", detail ?? "Ollama is unreachable or a model is missing.");
    case 502:
      return offlineError();
    default:
      return new ApiError("unexpected", detail ?? `The backend returned status ${status}.`);
  }
}

export function toApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error;
  return new ApiError("unexpected", error instanceof Error ? error.message : String(error));
}
