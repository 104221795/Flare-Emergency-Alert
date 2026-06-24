"use client";

import TemplateDiffPanel from "./TemplateDiffPanel";

export default function DraftReview({
  workflow,
  setWorkflow,
  alerts,
  proceedToTranslation,
  loadingAction,
  languages,
  setLanguages,
  languageOptions,
}) {
  if (!workflow.body) return null;

  const allSelected =
    languages.length === languageOptions.length;

  const risk =
    workflow.template_review
      ?.risk || "low";

  let statusLabel =
    "Template Aligned";

  let statusStyle =
    "border-emerald-900 bg-emerald-950/40 text-emerald-200";

  if (
    risk === "moderate" ||
    workflow.needs_draft_review
  ) {
    statusLabel =
      "AI Draft — Review Recommended";

    statusStyle =
      "border-amber-800 bg-amber-950/40 text-amber-200";
  }

  if (risk === "high") {
    statusLabel =
      "High Drift — Manual Review Required";

    statusStyle =
      "border-red-900 bg-red-950/40 text-red-200";
  }

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="text-lg font-semibold">
          Draft Review
        </h2>

        <span
          className={`rounded-full border px-3 py-1 text-xs font-semibold text-center w-full sm:w-auto ${statusStyle}`}
        >
          {statusLabel}
        </span>
      </div>

      <div className="mt-3 space-y-2">
        {alerts.map((alert, index) => (
          <div
            key={index}
            className={`mt-3 rounded-xl p-3 text-sm ${
              alert.type === "warning"
                ? "border border-amber-800 bg-amber-950/40 text-amber-200"
                : alert.type === "success"
                ? "border border-emerald-900 bg-emerald-950/40 text-emerald-200"
                : "border border-slate-700 bg-slate-950 text-slate-300"
            }`}
          >
            {alert.text}
          </div>
        ))}
      </div>

      <div className="mt-5 space-y-4">
  
        <div className="grid gap-4 md:grid-cols-[220px_1fr] md:items-end">
          <div>
            <label
              htmlFor="draft-severity"
              className="mb-2 block text-sm font-medium text-slate-300"
            >
              Severity
            </label>
            <select
              id="draft-severity"
              value={workflow.severity}
              onChange={(e) =>
                setWorkflow((prev) => ({
                  ...prev,
                  severity: e.target.value,
                }))
              }
              className="w-full cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-4 py-3"
            >
              {["Low", "Medium", "High", "Critical"].map(
                (severity) => (
                  <option
                    key={severity}
                    value={severity}
                    className="bg-slate-900"
                  >
                    {severity}
                  </option>
                )
              )}
            </select>
          </div>

          <div>
            <label
              htmlFor="draft-subject"
              className="mb-2 block text-sm font-medium text-slate-300"
            >
              Subject
            </label>
            

            <input
              id="draft-subject"
              value={workflow.subject}
              onChange={(e) =>
                setWorkflow((prev) => ({
                  ...prev,
                  subject: e.target.value,
                }))
              }
              placeholder="Subject"
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-red-500"
            />
          </div>
        </div>

        <label
          htmlFor="draft-body"
          className="mt-4 mb-2 block text-sm font-medium text-slate-300"
        >
          Body
        </label>

        <textarea
          id="draft-body"
          value={workflow.body}
          onChange={(e) =>
            setWorkflow((prev) => ({
              ...prev,
              body: e.target.value,
            }))
          }
          className="min-h-44 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-red-500 sm:min-h-60"
        />
      </div>


      <TemplateDiffPanel
        review={workflow.template_review}
        workflow={workflow}
      />

      <div className="mt-5 border-t border-slate-800 pt-5">
        <p className="mb-3 text-sm font-semibold text-slate-200">
          Target Languages
        </p>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            aria-pressed={allSelected}
            onClick={() =>
              setLanguages(
                languageOptions.map(
                  (item) => item.value
                )
              )
            }
            className={`rounded-full px-4 py-2 text-sm font-medium transition ${
              allSelected
                ? "bg-red-600 text-white"
                : "border border-slate-700 bg-slate-950 text-slate-300 hover:bg-slate-800"
            }`}
          >
            All Languages
          </button>

          {languageOptions.map((lang) => {
            const active =
              languages.includes(lang.value);

            return (
              <button
                key={lang.value}
                type="button"
                aria-pressed={active}
                onClick={() => {
                  if (
                    allSelected &&
                    active
                  ) {
                    setLanguages([
                      lang.value,
                    ]);
                    return;
                  }

                  setLanguages((prev) =>
                    active
                      ? prev.filter(
                          (item) =>
                            item !==
                            lang.value
                        )
                      : [
                          ...prev,
                          lang.value,
                        ]
                  );
                }}
                className={`rounded-full px-4 py-2 text-sm font-medium transition ${
                  active
                    ? "bg-red-600 text-white"
                    : "border border-slate-700 bg-slate-950 text-slate-300 hover:bg-slate-800"
                }`}
              >
                {lang.label}
              </button>
            );
          })}
        </div>
      </div>

      <div className="mt-5 border-t border-slate-800 pt-5">
        <button
          onClick={proceedToTranslation}
          disabled={loadingAction !== null}
          className="w-full rounded-xl bg-red-600 px-5 py-3 font-semibold transition hover:bg-red-500 disabled:opacity-60 sm:w-auto"
        >
          <span className="flex items-center justify-center gap-2">
            {loadingAction === "translate" && (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
            )}
            {loadingAction === "translate"
              ? "Translating..."
              : "Translate Message"}
          </span>
        </button>
      </div>
    </section>
  );
}
