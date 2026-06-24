"use client";

import { useEffect, useMemo, useState } from "react";

import EmptyState from "./EmptyState";
import SectionCard from "./SectionCard";
import {
  cx,
  formatEventLabel,
  formatStatusLabel,
  getStatusClasses,
} from "./utils";

const PAGE_SIZE = 6;

function getLogTime(log) {
  const raw = log.timestamp || log.created_at;

  if (!raw) return 0;

  const parsed = new Date(raw).getTime();

  return Number.isFinite(parsed) ? parsed : 0;
}

export default function RecentEventsPanel({ logs }) {
  const [page, setPage] = useState(1);

  const sortedLogs = useMemo(() => {
    return [...logs].sort((a, b) => getLogTime(b) - getLogTime(a));
  }, [logs]);

  const pages = Math.max(1, Math.ceil(sortedLogs.length / PAGE_SIZE));

  const visibleLogs = sortedLogs.slice(
    (page - 1) * PAGE_SIZE,
    page * PAGE_SIZE
  );

  useEffect(() => {
    setPage(1);
  }, [logs.length]);

  return (
    <SectionCard title="Recent System Events">
      <div className="space-y-3">
        {visibleLogs.map((log, index) => (
          <div
            key={`${log.timestamp || log.created_at}-${log.event}-${index}`}
            className="relative rounded-2xl border border-slate-800 bg-slate-950 p-4"
          >
            <div className="absolute left-0 top-5 h-2 w-2 -translate-x-1 rounded-full bg-red-500" />

            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="truncate font-medium text-white">
                  {formatEventLabel(log.event)}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Actor: {log.actor || "Unknown"}
                </p>
              </div>

              <span
                className={cx(
                  "shrink-0 rounded-full border px-2.5 py-1 text-xs font-semibold",
                  getStatusClasses(log.status)
                )}
              >
                {formatStatusLabel(log.status || log.level)}
              </span>
            </div>

            <div className="mt-2 h-4 max-w-full overflow-hidden">
              {log.details ? (
                <p
                  title={log.details}
                  className="truncate text-xs leading-4 text-slate-500"
                >
                  {log.details}
                </p>
              ) : (
                <span className="block h-4" />
              )}
            </div>

            <p className="mt-3 text-xs text-slate-500">
              {log.timestamp ? new Date(log.timestamp).toLocaleString() : "-"}
            </p>
          </div>
        ))}

        {!logs.length && (
          <EmptyState
            title="No recent system events"
            description="System activity logs will appear after workflow actions."
          />
        )}
      </div>

      {logs.length > PAGE_SIZE && (
        <div className="mt-4 flex flex-col gap-3 border-t border-slate-800 pt-4 sm:flex-row sm:items-center sm:justify-between">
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
      )}
    </SectionCard>
  );
}