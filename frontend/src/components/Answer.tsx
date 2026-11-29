import type { QueryResponse, Source } from "../api/types";
import { DASH } from "../format";
import { Card } from "./Card";

const SOURCE_LABELS: Record<Source, string> = {
  cache: "Cache",
  small: "Small model",
  large: "Large model",
};

interface AnswerProps {
  response: Pick<QueryResponse, "answer" | "source" | "model">;
}

export function Answer({ response }: AnswerProps) {
  return (
    <Card title="Answer">
      <p className="mb-3 text-sm wrap-anywhere text-slate-600">
        Source: {SOURCE_LABELS[response.source]} | Model: {response.model ?? DASH}
      </p>
      <p className="leading-relaxed wrap-anywhere whitespace-pre-wrap">
        {response.answer || "The answer is empty."}
      </p>
    </Card>
  );
}
