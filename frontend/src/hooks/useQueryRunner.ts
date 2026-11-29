import { useState } from "react";

import { runQuery } from "../api/client";
import { type ApiError, toApiError } from "../api/errors";
import type { QueryOptions, QueryRequest, QueryResponse } from "../api/types";

export type QueryState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "success"; response: QueryResponse; options: QueryOptions }
  | { status: "error"; error: ApiError };

export function useQueryRunner(onSettled: () => void) {
  const [state, setState] = useState<QueryState>({ status: "idle" });

  async function run(query: QueryRequest): Promise<void> {
    setState({ status: "loading" });
    try {
      const response = await runQuery(query);
      setState({ status: "success", response, options: query.options });
    } catch (error) {
      setState({ status: "error", error: toApiError(error) });
    }
    onSettled();
  }

  return { state, run };
}
