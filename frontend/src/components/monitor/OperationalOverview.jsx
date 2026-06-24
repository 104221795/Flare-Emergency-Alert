import { Activity, CheckCircle2, Clock, ShieldCheck } from "lucide-react";

import MetricCard from "./MetricCard";
import RingGauge from "./RingGauge";
import { formatValue } from "./utils";

export default function OperationalOverview({ summary, advanced }) {
  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-900/80 p-4 shadow-xl shadow-black/10 sm:p-6">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div className="max-w-2xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-emerald-900/60 bg-emerald-950/30 px-3 py-1 text-sm text-emerald-300">
            <ShieldCheck size={16} />
            Operational Monitor
          </div>

          <h2 className="mt-4 text-2xl font-black tracking-tight text-white sm:text-3xl">
            Emergency workflow health
          </h2>

          <p className="mt-2 text-sm leading-relaxed text-slate-400 sm:text-base">
            Tracks completed alert delivery, SLA compliance, recipient coverage,
            retries, fallback usage, and recent system activity.
          </p>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:w-120">
          <MetricCard
            label="Total Incidents"
            value={formatValue(summary.total_incidents)}
            helper="Emergency workflows observed by the monitor."
            icon={Activity}
          />

          <MetricCard
            label="Average Retry"
            value={formatValue(summary.avg_retry)}
            helper="Additional send attempts across completed dispatches."
            icon={Clock}
            tone={summary.avg_retry > 0 ? "amber" : "slate"}
          />
        </div>
      </div>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <RingGauge
          label="SLA Rate"
          value={advanced.sla_rate}
          helper="Successful or partially successful workflows completed within the end-to-end SLA threshold."
          icon={Clock}
        />

        <RingGauge
          label="Delivery Coverage"
          value={summary.delivery_coverage}
          helper="Recipient endpoints reached successfully, including fallback attempts."
          icon={CheckCircle2}
        />
      </div>
    </section>
  );
}