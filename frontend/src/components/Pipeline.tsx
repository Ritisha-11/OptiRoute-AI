import type { QueryOptions, QueryResponse } from "../api/types";
import { CacheStage } from "./CacheStage";
import { Card } from "./Card";
import { MonitoringStage } from "./MonitoringStage";
import { OptimizationStage } from "./OptimizationStage";
import { RoutingStage } from "./RoutingStage";
import { ValidationStage } from "./ValidationStage";

interface PipelineProps {
  response: QueryResponse;
  options: QueryOptions;
}

export function Pipeline({ response, options }: PipelineProps) {
  return (
    <Card title="What happened, step by step">
      <ol className="-my-3 divide-y divide-slate-200">
        <OptimizationStage optimization={response.optimization} enabled={options.optimize} />
        <CacheStage cache={response.cache} enabled={options.cache} source={response.source} />
        <RoutingStage response={response} options={options} />
        <ValidationStage
          validation={response.validation}
          enabled={options.validate}
          source={response.source}
        />
        <MonitoringStage metrics={response.metrics} />
      </ol>
    </Card>
  );
}
