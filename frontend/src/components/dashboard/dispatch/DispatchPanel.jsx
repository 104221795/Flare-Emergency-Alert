"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import DispatchSummaryCards from "./DispatchSummaryCards";
import DispatchPreviewPanel from "./DispatchPreviewPanel";
import RecipientScopeSelector from "./RecipientScopeSelector";
import SendChannelsPanel from "./SendChannelsPanel";
import DispatchActions from "./DispatchActions";
import SeverityConfirmModal from "./SeverityConfirmModal";
import DispatchCountdownModal from "./DispatchCountdownModal";
import DeliveryResultsPanel from "./DeliveryResultsPanel";

import {
  buildDeliveryRows,
  buildPreviewContent,
  getPlatformInfo,
} from "./dispatchUtils";

const DEFAULT_COUNTDOWN_SECONDS =
  Number(
    process.env
      .NEXT_PUBLIC_DISPATCH_COUNTDOWN_SECONDS
  ) || 30;

const getCountdownSeconds = () =>
  Number(process.env.NEXT_PUBLIC_DISPATCH_COUNTDOWN_SECONDS) || 30;

export default function DispatchPanel({
  workflow,
  loadingAction,
  recipientScope,
  setRecipientScope,
  recipientOptions,
  dispatchNotice,
  approveAndSend,
  runDryRunSend,
  clearWorkflow,
  loadConversation,
  emptyWorkflow,
}) {
  const [channelTab, setChannelTab] = useState("email");
  const [languageTab, setLanguageTab] = useState("all");
  const [sendMode, setSendMode] = useState([]);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [clearConfirmOpen, setClearConfirmOpen] = useState(false);
  const [confirmText, setConfirmText] = useState("");
  const [scopeSearch, setScopeSearch] = useState("");
  const [countdownOpen, setCountdownOpen] = useState(false);
  const [secondsLeft, setSecondsLeft] = useState(getCountdownSeconds());
  const [pendingMode, setPendingMode] = useState("all");
  const [pendingConfirmationText, setPendingConfirmationText] = useState("");
  const loadConversationRef = useRef(loadConversation);

  useEffect(() => {
    loadConversationRef.current = loadConversation;
  }, [loadConversation]);

  const translations = workflow.translations || {};

  const departmentCounts = useMemo(() => {
    const map = {};

    (recipientOptions || []).forEach((row) => {
      const dept = row.department?.trim();
      if (!dept) return;
      map[dept] = (map[dept] || 0) + 1;
    });

    return Object.entries(map).sort((a, b) => a[0].localeCompare(b[0]));
  }, [recipientOptions]);

  const filteredDepartments = departmentCounts.filter(([dept]) =>
    dept.toLowerCase().includes(scopeSearch.toLowerCase())
  );

  const showSearch = departmentCounts.length > 5;

  const allDepartmentValues = departmentCounts.map(
    ([dept]) => `department:${dept}`
  );

  const allSelected =
    recipientScope.includes("all") ||
    recipientScope.length === allDepartmentValues.length;

  const selectedCount = allSelected
    ? recipientOptions.length
    : recipientOptions.filter((row) =>
        recipientScope.includes(`department:${row.department}`)
      ).length;

  const severity = workflow.severity || "Medium";

  const deliveryRows = buildDeliveryRows(workflow);

  const {
    primaryPlatforms,
    fallbackPlatforms,
    platforms,
    hasEmail,
    hasSMS,
    hasTelegram,
    channelTabs,
  } = getPlatformInfo(workflow);

  useEffect(() => {
    if (channelTabs.length && !channelTabs.includes(channelTab)) {
      setChannelTab(channelTabs[0]);
    }
  }, [channelTab, channelTabs]);

  useEffect(() => {
    if (!platforms.length) return;

    setSendMode((prev) => {
      if (Array.isArray(prev) && prev.length > 0) return prev;
      return platforms;
    });
  }, [platforms]);

  const languageTabs = useMemo(() => {
    const translatedLanguages = Object.keys(translations);

    return translatedLanguages.length
      ? ["all", "english", ...translatedLanguages]
      : ["english"];
  }, [translations]);

  useEffect(() => {
    if (!languageTabs.includes(languageTab)) {
      setLanguageTab(languageTabs[0]);
    }
  }, [languageTabs, languageTab]);

  const previewContent = buildPreviewContent(workflow, languageTab);

  const pendingSmsPollKey = useMemo(() => {
    if (!workflow?.conversation_id) return "";

    const results = [];
    const payload = workflow || {};
    const lastDelivery =
      payload.delivery_result ||
      payload.last_delivery ||
      payload;

    if (
      lastDelivery?.results?.sms &&
      Array.isArray(lastDelivery.results.sms.results)
    ) {
      results.push(...lastDelivery.results.sms.results);
    }

    if (Array.isArray(payload.delivery_attempts)) {
      for (const attempt of payload.delivery_attempts) {
        if (
          attempt?.results?.sms &&
          Array.isArray(attempt.results.sms.results)
        ) {
          results.push(...attempt.results.sms.results);
        }
      }
    }

    const pendingIds = results
      .filter((row) => String(row?.status || "").toLowerCase() === "pending")
      .map((row, index) => row?.message_id || row?.recipient || `pending-${index}`)
      .sort();

    if (!pendingIds.length) return "";

    return `${workflow.conversation_id}:${pendingIds.join("|")}`;
  }, [workflow]);

  // Auto-poll once per pending SMS batch. This avoids restarting a new
  // interval every time loadConversation updates workflow state.
  useEffect(() => {
    if (!pendingSmsPollKey) return;
    if (!workflow?.conversation_id) return;

    const pollIntervalMs =
      Number(process.env.NEXT_PUBLIC_SMS_POLL_INTERVAL_MS) || 2000;

    const pollTimeoutMs =
      Number(process.env.NEXT_PUBLIC_SMS_POLL_TIMEOUT_MS) || 10000;

    const deadline = Date.now() + pollTimeoutMs;
    let cancelled = false;

    const doPoll = async () => {
      if (cancelled) return;

      try {
        await loadConversationRef.current?.(workflow.conversation_id, {
          refreshPlatforms: false,
        });
      } catch {
        // Ignore transient polling errors. The interval stops at timeout.
      }
    };

    const intervalId = window.setInterval(async () => {
      if (cancelled) return;

      if (Date.now() > deadline) {
        window.clearInterval(intervalId);
        return;
      }

      await doPoll();
    }, pollIntervalMs);

    void doPoll();

    return () => {
      cancelled = true;
      window.clearInterval(intervalId);
    };
  }, [pendingSmsPollKey, workflow?.conversation_id]);

  function startCountdown(mode, confirmationTextValue = "") {
    if (countdownOpen) return;

    setPendingMode(mode);
    setPendingConfirmationText(confirmationTextValue);
    setSecondsLeft(getCountdownSeconds());
    setCountdownOpen(true);
  }

  function handleConfirmClearWorkflow() {
    clearWorkflow(emptyWorkflow());
    setClearConfirmOpen(false);
  }

  useEffect(() => {
    if (!countdownOpen) return;

    if (secondsLeft <= 0) {
      setCountdownOpen(false);
      setSecondsLeft(DEFAULT_COUNTDOWN_SECONDS);

      (async () => {
        try {
          await approveAndSend(pendingMode, pendingConfirmationText);
        } catch (err) {
          console.error(err);
        }
      })();

      return;
    }

    const timer = setTimeout(() => {
      setSecondsLeft((prev) => prev - 1);
    }, 1000);

    return () => clearTimeout(timer);
  }, [countdownOpen, secondsLeft, pendingMode, pendingConfirmationText, approveAndSend]);

  if (!workflow.body) return null;

  const severityColor = {
    Low: "bg-emerald-950 text-emerald-300",
    Medium: "bg-yellow-950 text-yellow-300",
    High: "bg-orange-950 text-orange-300",
    Critical: "bg-red-950 text-red-300",
  };

  return (
    <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="text-lg font-semibold">Final Dispatch Review</h2>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold border text-center w-full sm:w-auto ${
            severityColor[workflow.severity] || severityColor.Medium
          }`}
        >
          Severity: {workflow.severity}
        </span>
      </div>

      {platforms.length ? (
        <div className="mt-2 space-y-1 text-sm text-slate-300">
          {!!primaryPlatforms.length && (
            <p>Primary: {primaryPlatforms.map(p => p.toUpperCase()).join(", ")}</p>
          )}

          {!!fallbackPlatforms.length && (
            <p className="text-amber-300">
              Fallback: {fallbackPlatforms.map(p => p.toUpperCase()).join(", ")}
            </p>
          )}
        </div>
      ) : (
        <p className="mt-2 text-sm text-amber-300">
          No delivery platforms are currently planned.
        </p>
      )}

      <div className="mt-5 space-y-4">
        <DispatchSummaryCards
          workflow={workflow}
          translations={translations}
          selectedCount={selectedCount}
          hasEmail={hasEmail}
          hasSMS={hasSMS}
          hasTelegram={hasTelegram}
          sendMode={sendMode}
        />

        <DispatchPreviewPanel
          channelTabs={channelTabs}
          channelTab={channelTab}
          setChannelTab={setChannelTab}
          languageTabs={languageTabs}
          languageTab={languageTab}
          setLanguageTab={setLanguageTab}
          previewContent={previewContent}
          hasEmail={hasEmail}
        />
      </div>
      
      <div className="mt-5 pt-0 space-y-4 rounded-2xl border border-slate-800 bg-slate-950 p-4">
        <RecipientScopeSelector
          scopeSearch={scopeSearch}
          setScopeSearch={setScopeSearch}
          showSearch={showSearch}
          recipientOptions={recipientOptions}
          recipientScope={recipientScope}
          setRecipientScope={setRecipientScope}
          filteredDepartments={filteredDepartments}
          allSelected={allSelected}
          allDepartmentValues={allDepartmentValues}
        />

        <SendChannelsPanel
          sendMode={sendMode}
          setSendMode={setSendMode}
          platforms={platforms}
        />
      </div>

      <DispatchActions
        loadingAction={loadingAction}
        workflow={workflow}
        sendMode={sendMode}
        runDryRunSend={runDryRunSend}
        setConfirmOpen={setConfirmOpen}
        setClearConfirmOpen={setClearConfirmOpen}
      />


      <SeverityConfirmModal
        open={confirmOpen}
        severity={severity}
        selectedCount={selectedCount}
        sendMode={sendMode}
        workflow={workflow}
        confirmText={confirmText}
        setConfirmText={setConfirmText}
        onCancel={() => {
          setConfirmOpen(false);
          setConfirmText("");
        }}
        onConfirm={() => {
          const confirmationTextValue = confirmText;
          setConfirmOpen(false);
          setConfirmText("");
          startCountdown(sendMode, confirmationTextValue);
        }}
      />

      {clearConfirmOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="clear-workflow-title"
          aria-describedby="clear-workflow-description"
        >
          <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-2xl">
            <h3 id="clear-workflow-title" className="text-xl font-semibold">
              Clear Workflow?
            </h3>

            <p id="clear-workflow-description" className="mt-3 text-sm text-slate-300">
              This will remove the current draft, translations,
              preview, and delivery results.
            </p>

            <div className="mt-5 flex flex-col gap-3 sm:flex-row">
              <button
                type="button"
                onClick={() => setClearConfirmOpen(false)}
                className="w-full rounded-xl border border-slate-700 px-5 py-3 font-semibold hover:bg-slate-800"
              >
                Cancel
              </button>

              <button
                type="button"
                onClick={handleConfirmClearWorkflow}
                className="w-full rounded-xl bg-red-600 px-5 py-3 font-semibold hover:bg-red-500"
              >
                Clear Workflow
              </button>
            </div>
          </div>
        </div>
      )}

      <DispatchCountdownModal
        open={countdownOpen}
        secondsLeft={secondsLeft}
        onCancel={() => {
          setCountdownOpen(false);
          setPendingConfirmationText("");
          setSecondsLeft(getCountdownSeconds());
        }}
      />

      {dispatchNotice && (
        <div className="mt-3 rounded-xl border border-emerald-900 bg-emerald-950/40 p-3 text-sm text-emerald-200" role="status" aria-live="polite">
          {dispatchNotice}
        </div>
      )}

      <DeliveryResultsPanel deliveryRows={deliveryRows} />
    </section>
  );
}
