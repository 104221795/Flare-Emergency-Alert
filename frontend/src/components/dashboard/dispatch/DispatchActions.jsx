export default function DispatchActions({
  loadingAction,
  workflow,
  sendMode,
  runDryRunSend,
  setConfirmOpen,
  setClearConfirmOpen,
}) {
  const isActionDisabled =
    !!loadingAction || !workflow.planned_platforms?.length;

  const helperText = !workflow.planned_platforms?.length
    ? "Select at least one available channel before testing or sending."
    : Array.isArray(sendMode) && sendMode.length === 0
    ? "Choose at least one send channel before testing or sending."
    : "";

  return (
    <div className="mt-5">
      {helperText && (
        <p className="mb-3 rounded-xl border border-amber-900 bg-amber-950/30 p-3 text-sm text-amber-200" role="status">
          {helperText}
        </p>
      )}

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <button
          type="button"
          disabled={loadingAction !== null}
          onClick={() => {
            if (loadingAction) return;
            setClearConfirmOpen(true);
          }}
          className="w-full rounded-xl border border-slate-700 px-5 py-3 font-semibold transition hover:bg-slate-800 sm:w-auto disabled:opacity-60"
        >
          <span className="flex items-center justify-center gap-2">
            {loadingAction === "clear" && (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-transparent" />
            )}
            Clear workflow
          </span>
        </button>

        <div className="flex flex-col gap-3 sm:flex-row">
          <button
            type="button"
            onClick={() => runDryRunSend(sendMode)}
            disabled={isActionDisabled || Boolean(helperText)}
            className="w-full rounded-xl border border-blue-700 bg-blue-950 px-5 py-3 font-semibold text-blue-200 transition hover:bg-blue-900 disabled:opacity-60 sm:w-auto"
          >
            <span className="flex items-center justify-center gap-2">
              {loadingAction === "test" && (
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-blue-200 border-t-transparent" />
              )}
              {loadingAction === "test" ? "Sending Test..." : "Send Test"}
            </span>
          </button>

          <button
            type="button"
            onClick={() => setConfirmOpen(true)}
            disabled={isActionDisabled || Boolean(helperText)}
            className="w-full rounded-xl bg-red-600 px-5 py-3 font-semibold transition hover:bg-red-500 disabled:opacity-60 sm:w-auto"
          >
            <span className="flex items-center justify-center gap-2">
              {loadingAction === "send" && (
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
              )}
              {loadingAction === "send" ? "Dispatching..." : "Approve & Send"}
            </span>
          </button>
        </div>
      </div>
    </div>
  );
}
