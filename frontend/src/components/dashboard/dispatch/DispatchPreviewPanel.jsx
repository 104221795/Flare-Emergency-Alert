import { useState } from "react";
import { ChevronDown } from "lucide-react";

export default function DispatchPreviewPanel({
  channelTabs,
  channelTab,
  setChannelTab,
  languageTabs,
  languageTab,
  setLanguageTab,
  previewContent,
  hasEmail,
}) {
  const [expanded, setExpanded] = useState(false);
  const [smsFullView, setSmsFullView] = useState(false);

  if (!channelTabs.length) return null;

  return (
    <>
      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <div>
          <p className="mb-2 text-xs uppercase tracking-wide text-slate-500">
            Delivery Channel Preview
          </p>

          <div className="flex flex-wrap gap-2">
            {channelTabs.map((item) => (
              <button
                key={item}
                onClick={() => setChannelTab(item)}
                className={`rounded-lg px-3 py-2 text-sm transition ${
                  channelTab === item
                    ? "bg-red-600 text-white"
                    : "border border-slate-700 bg-slate-950 hover:bg-slate-800"
                }`}
              >
                {item === "email" ? "Email" : item === "sms" ? "SMS" : "Telegram"}
              </button>
            ))}
          </div>
        </div>

        <div>
          <p className="mb-2 text-xs uppercase tracking-wide text-slate-500">
            Language View
          </p>

          <div className="flex flex-wrap gap-2">
            {languageTabs.map((item) => (
              <button
                key={item}
                onClick={() => setLanguageTab(item)}
                className={`rounded-lg px-3 py-2 text-sm transition ${
                  languageTab === item
                    ? "bg-red-600 text-white"
                    : "border border-slate-700 bg-slate-950 hover:bg-slate-800"
                }`}
              >
                {item === "all"
                  ? "All Languages"
                  : item === "english"
                  ? "English"
                  : item.toUpperCase()}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-4">
        <div className="flex items-center justify-between mb-2">
          <p className="text-xs uppercase tracking-wide text-slate-500">
            Preview
          </p>

          <button
            onClick={() => setExpanded((prev) => !prev)}
            className="flex items-center justify-center rounded-lg border border-slate-700 p-2 transition hover:bg-slate-800 active:scale-95"
            title={expanded ? "Collapse preview" : "Expand preview"}
          >
            <ChevronDown
              size={18}
              className={`transition-transform duration-300 ${
                expanded ? "rotate-180" : ""
              }`}
            />
          </button>
        </div>

        <div
          className={`transition-all duration-300 ease-in-out ${
            expanded
              ? "max-h-[80vh] overflow-y-auto"
              : "max-h-104 overflow-y-auto"
          }`}
        >
          {channelTab === "email" ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-500">
                Email Preview
              </p>

              <div className="mt-3 overflow-hidden rounded-2xl border border-slate-800 bg-slate-900 text-slate-100 shadow">
                {/* Header */}
                <div className="border-b border-slate-800 px-5 py-4">
                  <p className="text-sm font-semibold text-white">
                    {previewContent.subject || "Emergency Alert"}
                  </p>

                  <div className="mt-2 space-y-1 text-xs text-slate-400">
                    <p>
                      From:{" "}
                      {process.env.NEXT_PUBLIC_EMAIL_NAME || "Flare Alerts"}
                    </p>
                    <p>To: Active Recipients</p>
                  </div>
                </div>

                {/* Body */}
                <div className="px-5 py-5">
                  <pre className="whitespace-pre-wrap font-sans text-sm leading-6 text-slate-200">
                    {previewContent.body}
                  </pre>
                </div>
              </div>
            </div>
          ) : channelTab === "sms" ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-500">
                SMS Preview
              </p>

              <div className="mt-3 rounded-2xl bg-slate-900 p-4">

                {/* 🔹 EXPANDED VIEW */}
                {smsFullView ? (
                  <div className="space-y-4">

                    {/* HEADER */}
                    <div className="flex items-center gap-3 border-b border-slate-800 pb-3">
                      <button
                        onClick={() => setSmsFullView(false)}
                        className="text-sm text-slate-400 hover:text-white"
                      >
                        ← Back
                      </button>

                      <div>
                        <p className="text-sm font-semibold text-white">
                          {process.env.NEXT_PUBLIC_EMAIL_NAME || "Emergency Alert System"}
                        </p>
                        <p className="text-xs text-slate-400">
                          {new Date().toLocaleTimeString([], {
                            hour: "2-digit",
                            minute: "2-digit",
                          })}
                        </p>
                      </div>
                    </div>

                    {/* FULL MESSAGE */}
                    <div className="rounded-2xl rounded-bl-md bg-slate-800 px-4 py-3 text-[15px] leading-6 text-white shadow">
                      <pre className="whitespace-pre-wrap font-sans">
                        {previewContent.subject}
                        {"\n\n"}
                        {previewContent.body}
                      </pre>
                    </div>
                  </div>
                ) : (
                  /* 🔹 TRUNCATED VIEW */
                  <div className="flex justify-start">
                    <div className="max-w-md rounded-2xl rounded-bl-md bg-slate-800 px-4 py-3 text-[15px] leading-5 text-white shadow">

                      <pre className="whitespace-pre-wrap font-sans">
                        {`${previewContent.subject}\n${previewContent.body}`.slice(0, 295)}
                      </pre>

                      {`${previewContent.subject}\n${previewContent.body}`.length > 295 && (
                        <div className="mt-3 pt-2 border-t border-slate-700">
                          <button
                            onClick={() => setSmsFullView(true)}
                            className="text-sm text-slate-400 hover:text-white"
                          >
                            View all →
                          </button>
                        </div>
                      )}

                      <p className="mt-2 text-right text-[10px] text-slate-400">
                        {new Date().toLocaleTimeString([], {
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4">
              <p className="text-xs uppercase tracking-wide text-slate-500">
                Telegram Preview
              </p>

              <div className="mt-3 rounded-2xl bg-[#0f172a] p-4">
                <div className="flex justify-start">
                  <div className="max-w-md rounded-2xl rounded-bl-md bg-[#1e293b] px-4 py-3 shadow-lg">

                    {/* SENDER NAME */}
                    <p className="text-xs font-medium text-blue-400">
                      {process.env.NEXT_PUBLIC_EMAIL_NAME || "Flare Alerts"}
                    </p>

                    {/* SUBJECT (BOLD) */}
                    <p className="mt-1 text-sm font-semibold text-white">
                      {previewContent.subject}
                    </p>

                    {/* BODY */}
                    <pre className="mt-1 whitespace-pre-wrap font-sans text-sm leading-5 text-slate-100">
                      {previewContent.body}
                    </pre>

                    {/* TIME */}
                    <p className="mt-2 text-right text-[10px] text-slate-400">
                      {new Date().toLocaleTimeString([], {
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}