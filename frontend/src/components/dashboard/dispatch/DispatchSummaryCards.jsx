const EMAIL_COST =
  Number(process.env.NEXT_PUBLIC_EMAIL_COST_PER_MESSAGE) || 0;

const SMS_COST =
  Number(process.env.NEXT_PUBLIC_SMS_COST_PER_MESSAGE) || 0;

const TELEGRAM_COST =
  Number(process.env.NEXT_PUBLIC_TELEGRAM_COST_PER_BROADCAST) || 0;

export default function DispatchSummaryCards({
  workflow,
  translations,
  selectedCount,
  hasEmail,
  hasSMS,
  hasTelegram,
  sendMode,
}) {
  const selectedChannels = Array.isArray(sendMode)
    ? sendMode
    : sendMode === "all"
    ? [
        ...(workflow.planned_platforms || []),
        ...(workflow.fallback_platforms || []),
      ]
    : sendMode
    ? [sendMode]
    : [];

  const selectedHasEmail = selectedChannels.includes("email");
  const selectedHasSMS = selectedChannels.includes("sms");
  const selectedHasTelegram = selectedChannels.includes("telegram");

  const totalChannels = new Set(selectedChannels).size;

  const departmentBreakdown =
    workflow.dispatch_estimate?.department_breakdown || null;

  return (
    <div className="mt-4 grid auto-rows-fr gap-3 grid-cols-2 lg:grid-cols-4">
      <div className="h-full rounded-2xl border border-slate-800 bg-slate-950 p-4 shadow-sm">
        <p className="text-xs uppercase tracking-wide text-slate-500">
          Channels
        </p>
        <p className="mt-3 text-4xl font-bold leading-none">
          {totalChannels}
        </p>
      </div>

      <div className="h-full rounded-2xl border border-slate-800 bg-slate-950 p-4 shadow-sm">
        <p className="text-xs uppercase tracking-wide text-slate-500">
          Languages
        </p>
        <p className="mt-3 text-4xl font-bold leading-none">
          {Object.keys(translations).length + 1}
        </p>
      </div>

      <div className="h-full rounded-2xl border border-slate-800 bg-slate-950 p-4 shadow-sm">
        <p className="text-xs uppercase tracking-wide text-slate-500">
          Status
        </p>
        <div className="mt-3 flex items-center gap-2">
          <p className="text-2xl font-bold leading-tight text-emerald-300">
            READY TO SEND
          </p>
        </div>
      </div>

      <div className="h-full rounded-2xl border border-slate-800 bg-slate-950 p-4 shadow-sm">
        <p className="text-xs uppercase tracking-wide text-slate-500">
          Estimated Delivery
        </p>

        <div className="mt-2 space-y-1 text-sm text-slate-300">
          {/* <p className="text-base font-bold">
            {selectedCount} Recipient{selectedCount === 1 ? "" : "s"}
          </p> */}

          {departmentBreakdown && (
            <div className="text-xs text-slate-400">
              {Object.entries(departmentBreakdown)
                .slice(0, 3)
                .map(([dept, count]) => (
                  <p key={dept}>
                    {dept}: {count}
                  </p>
                ))}

              {Object.keys(departmentBreakdown).length > 3 && (
                <p>+ more...</p>
              )}
            </div>
          )}

          {selectedHasEmail && (
            <p>
              {selectedCount} Email{selectedCount === 1 ? "" : "s"}
            </p>
          )}

          {selectedHasSMS && (
            <p>
              {selectedCount} SMS Message{selectedCount === 1 ? "" : "s"}
            </p>
          )}

          {selectedHasTelegram && <p>Telegram Broadcast</p>}

          <p className="pt-1 text-amber-300">
            Cost ~ $
            {(
              (selectedHasEmail ? selectedCount * EMAIL_COST : 0) +
              (selectedHasSMS
                ? selectedCount * SMS_COST
                : 0) +
              (selectedHasTelegram ? TELEGRAM_COST : 0)
            ).toFixed(2)}
          </p>
        </div>
      </div>
    </div>
  );
}