"use client";

export default function TemplateDiffPanel({
  review,
  workflow,
}) {
  if (!review) return null;

  const badgeStyle =
    review.risk === "low"
      ? "border-emerald-800 bg-emerald-950/40 text-emerald-300"
      : review.risk === "moderate"
      ? "border-amber-800 bg-amber-950/40 text-amber-300"
      : "border-red-900 bg-red-950/40 text-red-300";

  return (
    <section className="mt-4 rounded-2xl border border-slate-800 bg-slate-900 p-5">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-base font-semibold text-white">
            Template Review
          </h3>
          <p className="text-sm text-slate-400">
            {review.template_name}
          </p>
        </div>

        <div
          className={`rounded-full border px-3 py-1 text-xs font-medium uppercase ${badgeStyle}`}
        >
          {review.risk} drift
        </div>
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
          <p className="mb-3 text-xs font-semibold uppercase text-slate-400">
            Official Template
          </p>

          <div className="whitespace-pre-wrap text-sm leading-7 text-slate-300">
            {review.template_segments?.map(
                (seg, i) => (
                    <div
                    key={i}
                    className={`mb-3 whitespace-pre-wrap rounded-lg p-2 text-sm leading-7 ${
                        seg.changed
                        ? "bg-red-950/20 text-red-200 border border-red-900/40"
                        : "text-slate-300"
                    }`}
                    >
                    {seg.text}
                    </div>
                )
            )}
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
          <p className="mb-3 text-xs font-semibold uppercase text-slate-400">
            AI Draft
          </p>

          <div className="whitespace-pre-wrap text-sm leading-7">
            {review.draft_segments?.map(
                (seg, i) => (
                    <div
                    key={i}
                    className={`mb-3 whitespace-pre-wrap rounded-lg p-2 text-sm leading-7 ${
                        seg.changed
                        ? "bg-emerald-950/20 text-emerald-200 border border-emerald-900/40"
                        : "text-slate-300"
                    }`}
                    >
                    {seg.text}
                    </div>
                )
            )}
          </div>
        </div>
      </div>

      <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950 p-4">
        <p className="text-xs font-semibold uppercase text-slate-400">
          Change Summary
        </p>

        <div className="mt-2 text-sm text-slate-300 space-y-1">
          <p>Added words: {review.added_count}</p>
          <p>Removed words: {review.removed_count}</p>
          <p>
            Review recommendation:{" "}
            {review.risk === "high"
              ? "Manual review strongly recommended."
              : review.risk === "moderate"
              ? "Quick review recommended."
              : "Looks safe to proceed."}
          </p>
        </div>
      </div>
    </section>
  );
}