import { cx, getRateTone } from "./utils";

export default function RingGauge({
  label,
  value,
  helper,
  icon: Icon,
}) {
  const parsed = Number(value);
  const rate = Number.isFinite(parsed)
    ? Math.min(100, Math.max(0, parsed))
    : 0;

  const strokeDasharray = `${rate} ${100 - rate}`;
  const tone = getRateTone(rate);

  const toneClass = {
    emerald: "text-emerald-300",
    amber: "text-amber-300",
    red: "text-red-300",
  }[tone];

  return (
    <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-4 shadow-xl shadow-black/10 sm:p-5">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-300">
            {label}
          </p>
          {helper && (
            <p className="mt-1 text-sm text-slate-400">
              {helper}
            </p>
          )}
        </div>

        {Icon && (
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-2 text-slate-300">
            <Icon size={18} />
          </div>
        )}
      </div>

      <div className="mt-5 flex items-center justify-center">
        <div className="relative h-32 w-32 sm:h-36 sm:w-36">
          <svg viewBox="0 0 36 36" className="h-full w-full -rotate-90">
            <path
              d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              fill="none"
              stroke="rgb(30 41 59)"
              strokeWidth="3.5"
            />
            <path
              d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              fill="none"
              stroke="currentColor"
              strokeWidth="3.5"
              strokeDasharray={strokeDasharray}
              strokeLinecap="round"
              className={cx("transition-all", toneClass)}
            />
          </svg>

          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <p className="text-3xl font-black text-white">{rate}%</p>
            <p className={cx("mt-1 text-xs font-semibold", toneClass)}>
              {rate >= 90 ? "Healthy" : rate >= 70 ? "Watch" : "At Risk"}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}