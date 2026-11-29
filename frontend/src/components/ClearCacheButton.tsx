import { useState } from "react";

import { clearCache } from "../api/client";
import { toApiError } from "../api/errors";

interface ClearCacheButtonProps {
  onCleared: () => void;
}

export function ClearCacheButton({ onCleared }: ClearCacheButtonProps) {
  const [isClearing, setIsClearing] = useState(false);
  const [message, setMessage] = useState("");

  async function handleClick(): Promise<void> {
    setIsClearing(true);
    setMessage("");
    try {
      const { cleared } = await clearCache();
      setMessage(`Saved answers cleared: ${cleared}`);
      onCleared();
    } catch (error) {
      setMessage(`Could not clear the saved answers. ${toApiError(error).message}`);
    } finally {
      setIsClearing(false);
    }
  }

  return (
    <div className="space-y-2">
      <button
        type="button"
        disabled={isClearing}
        onClick={() => void handleClick()}
        className="w-full cursor-pointer sm:w-auto rounded-md border border-slate-300 px-3 py-2 text-sm font-medium hover:bg-slate-100 disabled:cursor-not-allowed disabled:text-slate-500"
      >
        Clear saved answers
      </button>
      <p role="status" className="text-sm text-slate-700">
        {message}
      </p>
    </div>
  );
}
