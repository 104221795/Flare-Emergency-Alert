import {
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  RefreshCw,
} from "lucide-react";

import MetricCard from "./MetricCard";
import { formatValue } from "./utils";

export default function MonitorMetricGrid({ summary }) {
  return (
    <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <MetricCard
        label="Success Rate"
        value={formatValue(summary.success_rate, "%")}
        helper="Successful send events over total send status events."
        icon={CheckCircle2}
        tone="emerald"
      />

      <MetricCard
        label="Failure Rate"
        value={formatValue(summary.failure_rate, "%")}
        helper="Failed send events over total send status events."
        icon={AlertTriangle}
        tone={summary.failure_rate > 0 ? "red" : "slate"}
      />

      <MetricCard
        label="Partial Failure"
        value={formatValue(summary.partial_failure_rate, "%")}
        helper="Some recipients succeeded while others failed."
        icon={AlertTriangle}
        tone={summary.partial_failure_rate > 0 ? "amber" : "slate"}
      />

      <MetricCard
        label="Fallback Rate"
        value={formatValue(summary.fallback_rate, "%")}
        helper="Completed dispatches that used fallback channels."
        icon={BarChart3}
        tone={summary.fallback_rate > 0 ? "amber" : "slate"}
      />
    </section>
  );
}