import EmptyState from "./EmptyState";
import SectionCard from "./SectionCard";
import HorizontalBar from "./HorizontalBar";
import { formatChannelLabel, formatValue } from "./utils";

export default function PlatformHealthPanel({ platforms }) {
  const maxAttempts = Math.max(
    ...platforms.map((platform) => platform.attempts || 0),
    1
  );

  return (
    <SectionCard title="Platform Health">
      <div className="space-y-3">
        {platforms.map((platform) => {
          const successRate = Number(platform["success_rate_%"] || 0);

          return (
            <div
              key={platform.channel}
              className="rounded-2xl border border-slate-800 bg-slate-950 p-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-semibold text-white">
                    {formatChannelLabel(platform.channel)}
                  </p>
                  <p className="mt-1 text-sm text-slate-400">
                    Attempts: {platform.attempts} · Avg latency:{" "}
                    {formatValue(platform.avg_latency_s, "s")}
                  </p>
                </div>

                <span className="shrink-0 rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-300">
                  {successRate}% success
                </span>
              </div>

              <div className="mt-4 space-y-3">
                <HorizontalBar
                  label="Attempts"
                  value={platform.attempts}
                  max={maxAttempts}
                  tone="blue"
                />

                <HorizontalBar
                  label="Success"
                  value={successRate}
                  max={100}
                  tone={successRate >= 90 ? "emerald" : successRate >= 70 ? "amber" : "red"}
                  suffix="%"
                />
              </div>
            </div>
          );
        })}

        {!platforms.length && (
          <EmptyState
            title="No platform health data"
            description="Platform reliability appears after dispatch attempts are logged."
          />
        )}
      </div>
    </SectionCard>
  );
}