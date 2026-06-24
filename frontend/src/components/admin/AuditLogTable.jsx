"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

function formatActor(actor) {
  if (!actor) return "Unknown";

  return actor
    .replace("(super_admin)", "(Super Admin)")
    .replace("(operator)", "(Operator)")
    .replace("(viewer)", "(Viewer)");
}

function formatEventType(eventType) {
  if (eventType === "admin_role_update") return "Admin Role Update";
  if (eventType === "create_recipient") return "Create Recipient";
  if (eventType === "update_recipient") return "Update Recipient";
  if (eventType === "toggle_recipient") return "Toggle Recipient";
  if (eventType === "import_recipient") return "Import Recipient";
  return eventType;
}

function formatTime(timestamp) {
  if (!timestamp) return "Unknown time";

  const raw =
    typeof timestamp === "string"
      ? timestamp.trim()
      : timestamp;

  if (!raw) return "Unknown time";

  const candidates =
    typeof raw === "string"
      ? [
          raw,
          raw.includes("T")
            ? raw
            : raw.replace(" ", "T"),
        ]
      : [raw];

  for (const value of candidates) {
    const date = new Date(value);

    if (!Number.isNaN(date.getTime())) {
      return date.toLocaleString("en-US", {
        weekday: "short",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    }
  }

  return "Unknown time";
}

export default function AuditLogTable({
  logs
}) {
  const [data, setData] = useState(logs || []);

  useEffect(() => {
    if (logs && logs.length > 0) {
      setData(logs);
    }
  }, [logs]);

  useEffect(() => {
    let interval;

    async function fetchLogs() {
      try {
        if (!logs && api.getAuditLogs) {
          const fresh = await api.getAuditLogs();
          setData([...fresh]);
        }
      } catch (err) {
        console.error("Failed to fetch audit logs", err);
      }
    }

    function startPolling() {
      fetchLogs();
      interval = setInterval(fetchLogs, 5000);
    }

    function stopPolling() {
      if (interval) clearInterval(interval);
    }

    function handleVisibility() {
      if (document.visibilityState === "visible") {
        startPolling();
      } else {
        stopPolling();
      }
    }

    handleVisibility();
    document.addEventListener("visibilitychange", handleVisibility);

    return () => {
      stopPolling();
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, [logs]);

  const [page, setPage] = useState(1);
  const pageSize = 6;

  const pages = Math.max(1, Math.ceil(data.length / pageSize));
  const visibleLogs = data.slice((page - 1) * pageSize, page * pageSize);

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
      <h2 className="text-lg font-semibold">
        Recent Audit Logs
      </h2>

      <div className="mt-4 space-y-3">
        {data.length === 0 && (
          <p className="mt-4 text-sm text-slate-500">
            No audit logs yet.
          </p>
        )}
        {visibleLogs.map((log, index) => (
          <div
            key={`${log.created_at || log.timestamp || "audit"}-${log.event_type}-${index}`}
            className="rounded-xl border border-slate-800 bg-slate-950 p-3"
          >
            <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div className="min-w-0">
                <p className="font-medium">
                  {formatEventType(log.event_type)}
                </p>

                <p className="mt-1 text-sm text-slate-400">
                  {log.meta_data?.details ||
                  log.metadata?.details ||
                  log.status}
                </p>
              </div>

              <div className="flex flex-wrap gap-2">
                <span className="w-fit rounded-lg border border-slate-700 bg-slate-900 px-2 py-1 text-xs text-slate-300">
                  Actor: {formatActor(log.actor || log.meta_data?.actor || log.metadata?.actor)}
                </span>
              </div>
            </div>

            <p className="mt-3 text-xs text-slate-500">
              {formatTime(log.created_at || log.timestamp)}
            </p>
          </div>
        ))}
      </div>
      <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-slate-400">
          Page {page} of {pages}
        </p>

        <div className="flex gap-2">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="rounded-xl border border-slate-700 px-3 py-2 text-sm text-slate-200 disabled:opacity-40"
          >
            Prev
          </button>

          <button
            onClick={() => setPage((p) => Math.min(pages, p + 1))}
            disabled={page === pages}
            className="rounded-xl border border-slate-700 px-3 py-2 text-sm text-slate-200 disabled:opacity-40"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
