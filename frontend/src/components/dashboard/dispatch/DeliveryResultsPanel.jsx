function formatPlatformLabel(platform) {
  const value = String(platform || "").trim();
  const normalized = value.toLowerCase();

  if (normalized === "sms") return "SMS";
  if (normalized === "email") return "Email";
  if (normalized === "telegram") return "Telegram";

  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

export default function DeliveryResultsPanel({ deliveryRows }) {
  // Guard clause: Hide the panel entirely if there are no results to show
  if (!deliveryRows.length) return null;

  return (
    <div className="mt-5 rounded-xl border border-slate-800 bg-slate-950 p-4">
      <h3 className="font-semibold">Delivery Results</h3>

      <div className="mt-4 space-y-3">
        {deliveryRows.map(({ platform, result, attempt }, index) => {
          const normalizedPlatform = String(platform || "").toLowerCase();
          const platformLabel = formatPlatformLabel(platform);
          const rawResults = result?.results;
          let resultsArray = [];

          if (typeof rawResults === "string") {
            try {
              const parsed = JSON.parse(rawResults);
              if (Array.isArray(parsed)) resultsArray = parsed;
              else if (parsed && typeof parsed === "object") resultsArray = Object.values(parsed);
            } catch (e) {
              resultsArray = [];
            }
          } else if (Array.isArray(rawResults)) {
            resultsArray = rawResults;
          } else if (rawResults && typeof rawResults === "object") {
            resultsArray = Object.values(rawResults);
          } else {
            resultsArray = [];
          }

          const statuses = resultsArray
            .map((r) => {
              if (!r) return null;
              if (typeof r === "string") return r.toLowerCase();
              if (typeof r.status === "string") return r.status.toLowerCase();
              if (typeof r.state === "string") return r.state.toLowerCase();
              return null;
            })
            .filter(Boolean);

          // Platform-level indicators may appear on the result itself (eg. `ok`, `success`, `status`).
          const topLevelOk =
            statuses.length === 0 &&
            (result?.ok === true || result?.success === true);
          const topLevelStatus = typeof result?.status === "string" ? result.status.toLowerCase() : null;

          // Normalize known state buckets so different backends can use 'sent' / 'delivered' / 'success' interchangeably.
          const deliveredStates = new Set(["delivered", "sent", "success"]);
          const failedStates = new Set(["failed", "error"]);
          const pendingStates = new Set(["pending", "queued", "sending"]);

          const finalStatus = (() => {
            const hasExplicitFailure =
              statuses.some((s) => failedStates.has(s)) ||
              (topLevelStatus && failedStates.has(topLevelStatus)) ||
              Boolean(result?.error);

            const hasExplicitPending =
              statuses.some((s) => pendingStates.has(s)) ||
              (topLevelStatus ? pendingStates.has(topLevelStatus) : false);

            if (hasExplicitFailure) {
              return "failed";
            }

            if (hasExplicitPending) {
              return "pending";
            }

            if (result?.ok === false) {
              return "failed";
            }

            if (
              statuses.length > 0 &&
              statuses.every((s) => deliveredStates.has(s))
            ) {
              return "delivered";
            }

            if (
              statuses.length === 0 &&
              (
                topLevelOk === true ||
                (topLevelStatus ? deliveredStates.has(topLevelStatus) : false)
              )
            ) {
              return "delivered";
            }

            return "unknown";
          })();

          const hasFailed = finalStatus === "failed";
          const hasPending = finalStatus === "pending";
          const allDelivered = finalStatus === "delivered";

          // Determine the reach: check for a list of recipients or default to 0
          const recipientCount = resultsArray.length;

          return (
            <div
              // key={`${platform}-${index}`}
              key={`${platform}-${attempt}-${result?.created_at}-${result?.ok}`}
              className="rounded-xl border border-slate-800 bg-slate-900 p-4"
            >
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  {/* Platform Identity (Email, Telegram, etc.) */}
                  <p className="font-medium">
                    {platformLabel}
                    {attempt && (
                      <span className="ml-2 text-xs font-normal text-slate-500">
                        Attempt {attempt}
                      </span>
                    )}
                  </p>

                  {/* Subtext: Specific count or platform-specific messaging */}
                  <p className="text-xs text-slate-400">
                    {recipientCount > 0
                      ? `${recipientCount} recipient(s)`
                      : normalizedPlatform === "telegram"
                      ? "Telegram broadcast"
                      : normalizedPlatform === "sms"
                      ? "SMS messages"
                      : "Dispatch attempt"}
                  </p>

                  {/* Timestamp Logic: Fallback mechanism for different API response formats */}
                  {(result?.created_at ||
                    result?.sent_at ||
                    result?.timestamp) && (
                    <p className="mt-1 text-xs text-slate-500">
                      {new Date(
                        result.created_at ||
                          result.sent_at ||
                          result.timestamp
                      ).toLocaleString()}
                    </p>
                  )}

                  {allDelivered && (
                    <p className="mt-1 text-xs text-emerald-400">
                      Delivery confirmed
                    </p>
                  )}

                  {hasPending && (
                    <p className="mt-1 text-xs text-yellow-400">
                      Sending SMS...
                    </p>
                  )}

                  {hasFailed && (
                    <p className="mt-1 text-xs text-red-400">
                      Some messages failed
                    </p>
                  )}
                </div>

                {/* Status Badge: Visual green/red indicator for success/failure */}
                <span
                  className={`rounded-full px-3 py-1 text-xs font-semibold ${
                    hasFailed
                      ? "bg-red-950 text-red-300"
                      : hasPending
                      ? "bg-yellow-950 text-yellow-300"
                      : allDelivered
                      ? "bg-emerald-950 text-emerald-300"
                      : "bg-slate-800 text-slate-300"
                  }`}
                >
                  {hasFailed
                    ? "Failed"
                    : hasPending
                    ? "Pending"
                    : allDelivered
                    ? "Delivered"
                    : "Unknown"}
                </span>
              </div>

              {/* Error Message: Only displayed if the platform dispatch failed */}
              {hasFailed && result?.error && (
                <p className="mt-3 text-sm text-red-300">
                  Error: {result.error}
                </p>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}