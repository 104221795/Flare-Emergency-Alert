"use client";

export default function TranslationReview({
  workflow,
  setWorkflow,
  loadingAction,
  regenerateTranslation,
  langLabels,
}) {
  const entries = Object.entries(
    workflow.translations || {}
  );

  const severityColor = {
    Low: "bg-emerald-950 text-emerald-300",
    Medium:
      "bg-yellow-950 text-yellow-300",
    High: "bg-orange-950 text-orange-300",
    Critical:
      "bg-red-950 text-red-300",
  };

  if (!entries.length) return null;

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="text-lg font-semibold">
          Edit Translations
        </h2>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold border text-center w-full sm:w-auto ${
            severityColor[workflow.severity] ||
            severityColor.Medium
          }`}
        >
          Severity: {workflow.severity}
        </span>
      </div>

    <p className="mt-1 text-sm text-slate-400 leading-relaxed">
      Review and adjust translated messages before final preview.
    </p>  

      {(workflow.needs_translation_review ||
        workflow.translation_status !== "success") && (
        <div className="mt-4 rounded-xl border border-amber-800 bg-amber-950/40 p-3 text-sm text-amber-200">
            Translation status:{" "}
            {workflow.translation_status
              ?.replace(/_/g, " ")
              ?.replace(/\b\w/g, (c) => c.toUpperCase())}
            . Please review or edit before final dispatch.
        </div>
      )}

      <div className="mt-5 space-y-6">
        {entries.map(([lang, message]) => (
          <div
            key={lang}
            className="rounded-xl border border-slate-800 bg-slate-950 p-4 shadow-sm"
          >
            <div className="mb-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="text-sm font-medium text-slate-300">
                  Language
                </p>

                <h3 className="font-semibold text-base">
                  {langLabels[lang] || lang}
                </h3>
              </div>

              <button
                onClick={() =>
                  regenerateTranslation(lang)
                }
                disabled={loadingAction !== null}
                className="rounded-lg border border-slate-700 px-3 py-2 text-sm transition hover:bg-slate-800 disabled:opacity-60 w-full sm:w-auto"
              >
                <span className="flex items-center justify-center gap-2">
                  {loadingAction === "translate" && (
                    <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-transparent" />
                  )}
                  Regenerate
                </span>
              </button>
            </div>

            <label
              htmlFor={`translation-subject-${lang}`}
              className="mb-2 block text-sm font-medium text-slate-300"
            >
              Subject
            </label>

            <input
              id={`translation-subject-${lang}`}
              value={message?.subject || ""}
              onChange={(e) =>
                setWorkflow((prev) => ({
                  ...prev,
                  translations: {
                    ...prev.translations,
                    [lang]: {
                      ...(prev.translations[
                        lang
                      ] || {}),
                      subject: e.target.value,
                    },
                  },
                }))
              }
              className="mb-3 w-full rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 outline-none focus:border-red-500"
            />

            <label
              htmlFor={`translation-body-${lang}`}
              className="mb-2 block text-sm font-medium text-slate-300"
            >
              Body
            </label>

            <textarea
              id={`translation-body-${lang}`}
              value={message?.body || ""}
              onChange={(e) =>
                setWorkflow((prev) => ({
                  ...prev,
                  translations: {
                    ...prev.translations,
                    [lang]: {
                      ...(prev.translations[
                        lang
                      ] || {}),
                      body: e.target.value,
                    },
                  },
                }))
              }
              className="min-h-44 sm:min-h-56 w-full rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 outline-none focus:border-red-500"
            />
          </div>
        ))}
      </div>
    </section>
  );
}
