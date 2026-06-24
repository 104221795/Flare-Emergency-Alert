export default function SeverityConfirmModal({
  open,
  severity,
  sendMode,
  workflow,
  selectedCount,
  confirmText,
  setConfirmText,
  onCancel,
  onConfirm,
}) {
  if (!open) return null;

  const needsTypedConfirm =
    severity === "High" ||
    severity === "Critical" ||
    selectedCount > 50;

  const channels =
    sendMode === "all"
      ? "ALL SELECTED CHANNELS"
      : Array.isArray(sendMode)
      ? sendMode.map((c) => c.toUpperCase()).join(", ")
      : sendMode.toUpperCase();

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="dispatch-confirm-title"
      aria-describedby="dispatch-confirm-description"
    >
      <div className="w-full max-w-lg rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-2xl">
        <h3 id="dispatch-confirm-title" className="text-xl font-semibold">
          Confirm Emergency Dispatch
        </h3>

        <p id="dispatch-confirm-description" className="mt-3 text-sm text-slate-300">
          You are about to send a{" "}
          <span className="font-semibold text-white">{severity}</span>{" "}
          severity emergency alert.
        </p>

        <div className="mt-4 space-y-1 rounded-xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300">
          <p>
            Channels:{" "}
            <span className="font-semibold text-white">{channels}</span>
          </p>

          <p>
            Recipients:{" "}
            <span className="font-semibold text-white">
              {selectedCount || 0}
            </span>
          </p>

          <p>
            Telegram Broadcast:{" "}
            {(workflow.dispatch_estimate?.telegram_count || 0) > 0
              ? "Enabled"
              : "Unavailable"}
          </p>
        </div>

        <div className="mt-4 rounded-xl border border-red-900 bg-red-950/40 p-3 text-sm text-red-200">
          Warning: This action will immediately notify all selected recipients.
          Please verify message content, recipient scope, and delivery channels
          before proceeding.
        </div>

        {needsTypedConfirm && (
          <div className="mt-4">
            <label
              htmlFor="dispatch-confirm-input"
              className="mb-2 block text-sm text-amber-300"
            >
              Type SEND to confirm this dispatch.
            </label>

            <input
              id="dispatch-confirm-input"
              value={confirmText}
              onChange={(e) => setConfirmText(e.target.value)}
              placeholder="Type SEND"
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-red-500"
            />
          </div>
        )}

        <div className="mt-5 flex flex-col gap-3 sm:flex-row">
          <button
            type="button"
            onClick={onCancel}
            className="w-full rounded-xl border border-slate-700 px-5 py-3 font-semibold hover:bg-slate-800 sm:w-auto"
          >
            Cancel
          </button>

          <button
            type="button"
            disabled={needsTypedConfirm && confirmText !== "SEND"}
            onClick={onConfirm}
            className="w-full rounded-xl bg-red-600 px-5 py-3 font-semibold text-white transition hover:bg-red-500 disabled:opacity-60"
          >
            Confirm & Send
          </button>
        </div>
      </div>
    </div>
  );
}
