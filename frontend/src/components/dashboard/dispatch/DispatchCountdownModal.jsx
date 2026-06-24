export default function DispatchCountdownModal({
  open,
  secondsLeft,
  onCancel,
}) {
  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="dispatch-countdown-title"
      aria-describedby="dispatch-countdown-description"
    >
      <div className="w-full max-w-lg rounded-2xl border border-red-900 bg-slate-900 p-6 text-center shadow-2xl">
        <h3 id="dispatch-countdown-title" className="text-xl font-semibold text-red-300">
          Dispatch Scheduled
        </h3>

        <p id="dispatch-countdown-description" className="mt-3 text-sm text-slate-300">
          Emergency alert queued. Sending automatically in
        </p>

        <p className="mt-2 text-6xl sm:text-7xl font-bold tracking-tight text-white" aria-live="assertive">
          {secondsLeft}
        </p>

        <p className="mt-3 text-sm text-slate-400">
          You can cancel during this safety window.
        </p>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <button
            type="button"
            onClick={onCancel}
            className="w-full rounded-xl border border-slate-700 px-5 py-3 font-semibold transition hover:bg-slate-800"
          >
            Cancel Dispatch
          </button>
        </div>
      </div>
    </div>
  );
}
