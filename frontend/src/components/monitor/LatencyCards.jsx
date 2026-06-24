import { Clock } from "lucide-react";

import { formatValue } from "./utils";

function LatencyBar({ label, value, max, helper }) {
  const numeric = Number(value || 0);
  const width = max > 0 ? Math.min(100, (numeric / max) * 100) : 0;

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4 sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-base font-semibold text-white">{label}</p>
          <p className="mt-2 text-3xl font-black text-white">
            {formatValue(value, "s")}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900 p-2 text-red-300">
          <Clock size={18} />
        </div>
      </div>

      <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-800">
        <div
          className="h-full rounded-full bg-red-500"
          style={{ width: `${width}%` }}
        />
      </div>

      <p className="mt-4 text-sm leading-relaxed text-slate-400">
        {helper}
      </p>
    </div>
  );
}

export default function LatencyCards({ summary }) {
  const rows = [
    {
      label: "Average Draft Latency",
      value: summary.avg_draft_latency,
      helper: "Average time from draft start to draft completion.",
    },
    {
      label: "Average Translation Latency",
      value: summary.avg_translation_latency,
      helper: "Average time from translation start to translation completion.",
    },
    {
      label: "Final Delivery Latency",
      value: summary.avg_final_delivery_latency,
      helper: "Average time from first send attempt until final successful delivery (including fallback).",
    },
  ];

  const max = Math.max(
    ...rows.map((row) => Number(row.value || 0)),
    1
  );

  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-900/80 p-4 shadow-xl shadow-black/10 sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-white sm:text-lg">
            Latency Breakdown
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Compare the three workflow stages in one place.
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950 p-2 text-red-300">
          <Clock size={18} />
        </div>
      </div>

      <div className="mt-5 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {rows.map((row) => (
          <LatencyBar
            key={row.label}
            label={row.label}
            value={row.value}
            max={max}
            helper={row.helper}
          />
        ))}
      </div>
    </section>
  );
}