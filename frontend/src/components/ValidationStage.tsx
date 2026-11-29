import type { Source, Validation } from "../api/types";
import { skipReason } from "../skipReason";
import { Stage } from "./Stage";
import { ValueList } from "./ValueList";

interface ValidationStageProps {
  validation: Validation | null;
  enabled: boolean;
  source: Source;
}

export function ValidationStage({ validation, enabled, source }: ValidationStageProps) {
  if (!validation) {
    return <Stage title="Validation" outcome={skipReason(enabled, source)} />;
  }
  const { passed, issues, escalated } = validation;
  return (
    <Stage title="Validation" outcome={passed ? "Passed." : "Did not pass."}>
      <ValueList
        items={[{ label: "Escalated to the large model", value: escalated ? "Yes" : "No" }]}
      />
      {issues.length > 0 && (
        <div className="text-sm">
          <p className="text-slate-600">Issues found</p>
          <ul className="list-disc pl-5 wrap-anywhere">
            {issues.map((issue, index) => (
              <li key={index}>{issue}</li>
            ))}
          </ul>
        </div>
      )}
    </Stage>
  );
}
