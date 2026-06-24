import EmptyState from "./EmptyState";
import HorizontalBar from "./HorizontalBar";
import SectionCard from "./SectionCard";
import { cx, formatChannelLabel } from "./utils";

export default function ChannelReliabilityPanel({ channels }) {
  if (!channels.length) {
    return (
      <SectionCard
        title="Channel Reliability"
        description="Success rate and attempt volume per delivery channel."
      >
        <EmptyState
          title="No channel activity yet"
          description="Email, SMS, Telegram, or other channel metrics will appear after dispatch attempts."
        />
      </SectionCard>
    );
  }

  const maxAttempts = Math.max(...channels.map((c) => c.attempts || 0), 1);

  return (
    <SectionCard
      title="Channel Reliability"
      description="Success rate and attempt volume per delivery channel."
    >
      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        {channels.map((channel) => {
          const successRate = Number(channel["success_rate_%"] || 0);

          return (
            <div
              key={channel.channel}
              className="rounded-2xl border border-slate-800 bg-slate-950 p-4 transition hover:border-slate-600"
            >
              <div className="mb-4 flex items-start justify-between gap-3">
                <div>
                  <p className="font-semibold text-white">
                    {formatChannelLabel(channel.channel)}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Attempts: {channel.attempts} · Success: {channel.success} ·
                    Failed: {channel.failed}
                  </p>
                </div>

                <span
                  className={cx(
                    "shrink-0 rounded-full border px-3 py-1 text-xs font-semibold",
                    successRate >= 90
                      ? "border-emerald-900 bg-emerald-950 text-emerald-300"
                      : successRate >= 70
                      ? "border-amber-900 bg-amber-950 text-amber-300"
                      : "border-red-900 bg-red-950 text-red-300"
                  )}
                >
                  {successRate}% success
                </span>
              </div>

              <div className="space-y-3">
                <HorizontalBar
                  label="Delivery Attempts"
                  value={channel.attempts}
                  max={maxAttempts}
                  tone="blue"
                />

                <HorizontalBar
                  label="Success Rate"
                  value={successRate}
                  max={100}
                  tone={successRate >= 90 ? "emerald" : successRate >= 70 ? "amber" : "red"}
                  suffix="%"
                />
              </div>
            </div>
          );
        })}
      </div>
    </SectionCard>
  );
}