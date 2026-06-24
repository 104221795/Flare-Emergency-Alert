export default function IncidentCard({
  variant = "history",
  title,
  subtitle,
  meta,
  badges = [],
  onClick,
  actions,
}) {
  const isDraft = variant === "draft";
  const isDeleted = variant === "deleted";

  const cardClass = isDraft
    ? "min-w-0 rounded-xl border border-amber-900/60 bg-black/20 p-3 transition hover:border-amber-700 hover:bg-slate-900"
    : isDeleted
    ? "min-w-0 rounded-xl border border-red-900 bg-slate-950 p-3 transition hover:border-red-700 hover:bg-slate-900"
    : "min-w-0 rounded-xl border border-slate-800 bg-slate-950 p-3 transition hover:border-slate-700 hover:bg-slate-900";

  return (
    <div className={cardClass}>
      <button
        type="button"
        onClick={onClick}
        className="w-full min-w-0 text-left"
      >
        <div className="flex min-w-0 flex-wrap items-center gap-2">
          <p
            className="min-w-0 truncate font-medium"
            title={title}
          >
            {title}
          </p>

          {!isDeleted &&
            badges.map((badge) => (
              <span
                key={badge.label}
                className={badge.className}
              >
                {badge.label}
              </span>
            ))}
        </div>

        {isDeleted &&
          badges.map((badge) => (
            <div
              key={badge.label}
              className="mt-2"
            >
              <span className={badge.className}>
                {badge.label}
              </span>
            </div>
        ))}

        {subtitle && (
          <p
            className={`mt-1 text-xs ${
              isDraft
                ? "text-amber-300"
                : "text-slate-500"
            }`}
          >
            {subtitle}
          </p>
        )}

        {meta && (
          <p
            className={`mt-1 text-xs ${
              isDraft
                ? "text-amber-400/70"
                : "text-slate-600"
            }`}
          >
            {meta}
          </p>
        )}
      </button>

      {actions && (
        <div className="mt-3 flex flex-wrap gap-2">
          {actions}
        </div>
      )}
    </div>
  );
}