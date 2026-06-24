"use client";

import { useState } from "react";

import EmptyState from "./EmptyState";
import SectionCard from "./SectionCard";
import {
  cx,
  formatChannelLabel,
  formatStatusLabel,
  formatValue,
  getStatusClasses,
} from "./utils";

function MobileIncidentCard({ incident }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-mono text-xs text-slate-400">{incident.id}</p>
          <p className="mt-1 text-sm font-semibold text-white">
            {incident.severity || "Unknown severity"}
          </p>
        </div>

        <span
          className={cx(
            "rounded-full border px-3 py-1 text-xs font-semibold",
            getStatusClasses(incident.status)
          )}
        >
          {formatStatusLabel(incident.status)}
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
        <div>
          <p className="text-xs text-slate-500">Channel</p>
          <p className="text-white">
            {incident.channel
              ? formatChannelLabel(incident.channel)
              : "-"}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Recipients</p>
          <p className="text-white">{incident.recipients ?? "-"}</p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Draft</p>
          <p className="text-white">{formatValue(incident.draft_latency, "s")}</p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Translation</p>
          <p className="text-white">
            {formatValue(incident.translation_latency, "s")}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Dispatch</p>
          <p className="text-white">
            {formatValue(incident.dispatch_latency, "s")}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">SLA Time</p>
          <p className="text-white">
            {incident.is_complete
              ? formatValue(incident.end_to_end_latency, "s")
              : "-"}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Retries</p>
          <p className="text-white">{incident.retries ?? "-"}</p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Fallback</p>
          <p className="text-white">{incident.fallback ? "Yes" : "No"}</p>
        </div>
      </div>
    </div>
  );
}

export default function WorkflowPerformanceTable({ incidents }) {
  const [page, setPage] = useState(1);
  const pageSize = 6;
  const pages = Math.max(1, Math.ceil(incidents.length / pageSize));
  const visibleRows = incidents.slice((page - 1) * pageSize, page * pageSize);

  if (!incidents.length) {
    return (
      <SectionCard
        title="Workflow Performance"
        description="Per-incident workflow timing and delivery status."
      >
        <EmptyState
          title="No incident logs available yet"
          description="Create and dispatch an alert to populate workflow performance data."
        />
      </SectionCard>
    );
  }

  return (
    <SectionCard
      title="Workflow Performance"
      description="Per-incident workflow timing and delivery status."
    >
      <div className="space-y-3 md:hidden">
        {visibleRows.map((incident) => (
          <MobileIncidentCard
            key={incident.row_id || incident.correlation_id}
            incident={incident}
          />
        ))}
      </div>

      <div className="hidden overflow-x-auto rounded-2xl border border-slate-800 md:block">
        <table className="w-full min-w-245 text-left text-sm">
          <thead className="border-b border-slate-800 bg-slate-950/80 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">Incident</th>
              <th className="px-4 py-3">Severity</th>
              <th className="px-4 py-3">Channel</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Recipients</th>
              <th className="px-4 py-3">Draft</th>
              <th className="px-4 py-3">Translation</th>
              <th className="px-4 py-3">Dispatch</th>
              <th className="px-4 py-3">SLA Time</th>
              <th className="px-4 py-3">Retries</th>
              <th className="px-4 py-3">Fallback</th>
            </tr>
          </thead>

          <tbody>
            {visibleRows.map((incident) => (
              <tr
                key={incident.row_id || incident.correlation_id}
                className="border-b border-slate-800/80 hover:bg-slate-800/30"
              >
                <td className="px-4 py-3 font-mono text-xs text-slate-300">
                  {incident.id}
                </td>
                <td className="px-4 py-3 text-slate-200">
                  {incident.severity || "-"}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {incident.channel
                    ? formatChannelLabel(incident.channel)
                    : "-"}
                </td>
                <td className="px-4 py-3">
                  <span
                    className={cx(
                      "rounded-full border px-2.5 py-1 text-xs font-semibold",
                      getStatusClasses(incident.status)
                    )}
                  >
                    {formatStatusLabel(incident.status)}
                  </span>
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {incident.recipients ?? "-"}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {formatValue(incident.draft_latency, "s")}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {formatValue(incident.translation_latency, "s")}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {formatValue(incident.final_delivery_latency, "s")}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {incident.is_complete
                    ? formatValue(incident.end_to_end_latency, "s")
                    : "-"}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {incident.retries ?? "-"}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {incident.fallback ? "Yes" : "No"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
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
    </SectionCard>
  );
}