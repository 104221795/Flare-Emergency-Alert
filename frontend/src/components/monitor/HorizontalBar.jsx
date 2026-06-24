import { cx } from "./utils";

export default function HorizontalBar({
  label,
  value,
  max = 100,
  tone = "emerald",
  suffix = "",
}) {
  const safeValue = Number(value || 0);
  const width = max > 0 ? Math.min(100, (safeValue / max) * 100) : 0;

  const colorMap = {
    emerald: "bg-emerald-500",
    amber: "bg-amber-500",
    red: "bg-red-500",
    blue: "bg-blue-500",
    slate: "bg-slate-500",
  };

  return (
    <div>
      <div className="mb-1 flex items-center justify-between gap-3 text-sm">
        <span className="truncate text-slate-300">{label}</span>
        <span className="shrink-0 font-semibold text-white">
          {safeValue}
          {suffix}
        </span>
      </div>

      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
        <div
          className={cx("h-full rounded-full", colorMap[tone])}
          style={{ width: `${width}%` }}
        />
      </div>
    </div>
  );
}