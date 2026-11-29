import { useCallback, useEffect, useRef, useState } from "react";

import { type ApiError, toApiError } from "../api/errors";

const POLL_INTERVAL_MS = 15_000;

interface ResourceState<T> {
  data: T | null;
  error: ApiError | null;
}

export interface Resource<T> extends ResourceState<T> {
  refresh: () => Promise<void>;
}

/** `load` must be a stable reference; a new one restarts polling. */
export function usePolledResource<T>(load: () => Promise<T>): Resource<T> {
  const [state, setState] = useState<ResourceState<T>>({ data: null, error: null });
  const lastIssued = useRef(0);
  const lastApplied = useRef(0);

  const refresh = useCallback(async () => {
    const id = ++lastIssued.current;
    let next: ResourceState<T>;
    try {
      next = { data: await load(), error: null };
    } catch (error) {
      next = { data: null, error: toApiError(error) };
    }
    // Polls and manual refreshes overlap, so an older reply must not replace a newer one.
    if (id > lastApplied.current) {
      lastApplied.current = id;
      setState(next);
    }
  }, [load]);

  useEffect(() => {
    void refresh();
    const timer = setInterval(() => void refresh(), POLL_INTERVAL_MS);
    return () => { clearInterval(timer); };
  }, [refresh]);

  return { ...state, refresh };
}
