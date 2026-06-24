const LABELS = {
  email: "Email",
  sms: "SMS",
  telegram: "Telegram",
};

export default function SendChannelsPanel({
  sendMode,
  setSendMode,
  platforms,
}) {
  const uniquePlatforms = Array.from(
    new Set((platforms || []).filter(Boolean))
  );

  const selectedChannels = Array.isArray(sendMode)
    ? sendMode
    : sendMode === "all"
    ? uniquePlatforms
    : sendMode
    ? [sendMode]
    : [];

  if (!uniquePlatforms.length) {
    return (
      <div className="mt-4 rounded-xl border border-amber-900 bg-amber-950/30 p-3 text-sm text-amber-200" role="status">
        No delivery channels are currently available.
      </div>
    );
  }

  function selectAll() {
    setSendMode(uniquePlatforms);
  }

  function togglePlatform(platform) {
    setSendMode((prev) => {
      const current = Array.isArray(prev) ? prev : [];

      if (current.includes(platform)) {
        return current.filter((p) => p !== platform);
      }

      return [...current, platform];
    });
  }

  const allSelected =
    uniquePlatforms.length > 0 &&
    uniquePlatforms.every((platform) =>
      selectedChannels.includes(platform)
    );

  return (
    <div className="mt-4">
      <p id="send-channels-label" className="mb-2 text-xs uppercase tracking-wide text-slate-400">
        Send Channels
      </p>

      <div className="flex flex-wrap gap-2" aria-labelledby="send-channels-label">
        {uniquePlatforms.length > 1 && (
          <button
            type="button"
            aria-pressed={allSelected}
            onClick={selectAll}
            className={`rounded-lg px-3 py-2 text-sm transition ${
              allSelected
                ? "bg-red-600 text-white"
                : "border border-slate-700 bg-slate-950 hover:bg-slate-800"
            }`}
          >
            All available channels
          </button>
        )}

        {uniquePlatforms.map((platform) => {
          const isActive = selectedChannels.includes(platform);

          return (
            <button
              key={platform}
              type="button"
              aria-pressed={isActive}
              onClick={() => togglePlatform(platform)}
              className={`rounded-lg px-3 py-2 text-sm transition ${
                isActive
                  ? "bg-red-600 text-white"
                  : "border border-slate-700 bg-slate-950 hover:bg-slate-800"
              }`}
            >
              {LABELS[platform] || platform}
            </button>
          );
        })}
      </div>
    </div>
  );
}
