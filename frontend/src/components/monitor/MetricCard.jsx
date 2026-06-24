import { cx } from "./utils";

export default function MetricCard({
  label,
  value,
  helper,
  icon: Icon,
  tone = "slate",
}) {
  const toneMap = {
    emerald: "border-slate-800 bg-slate-900 text-emerald-300",
    amber: "border-slate-800 bg-slate-900 text-amber-300",
    red: "border-slate-800 bg-slate-900 text-red-300",
    blue: "border-slate-800 bg-slate-900 text-blue-300",
    slate: "border-slate-800 bg-slate-900 text-white",
  };

  return (
    <div
      className={cx(
        "rounded-2xl border p-4 shadow-lg shadow-black/10 transition hover:-translate-y-0.5 hover:border-slate-600",
        toneMap[tone]
      )}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-300">
            {label}
          </p>
          <p className="mt-2 wrap-break-word text-2xl font-bold text-white sm:text-3xl">
            {value}
          </p>
        </div>

        {Icon && (
          <div className="shrink-0 rounded-xl border border-slate-800 bg-slate-950/80 p-2">
            <Icon size={18} />
          </div>
        )}
      </div>

      {helper && (
        <p className="mt-3 text-xs leading-relaxed text-slate-500">
          {helper}
        </p>
      )}
    </div>
  );
}