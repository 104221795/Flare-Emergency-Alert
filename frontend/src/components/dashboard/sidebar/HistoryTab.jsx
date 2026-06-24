"use client";

import { useMemo, useState } from "react";
import SidebarPagination from "./SidebarPagination";
import IncidentCard from "./IncidentCard";
import {
  getWorkflowDisplayId,
  getWorkflowTitle,
} from "@/lib/historyWorkflow";

const PAGE_SIZE = 3;

export default function HistoryTab({
  historyLoading,
  historySearch,
  setHistorySearch,
  historyFilter,
  setHistoryFilter,
  historySort,
  setHistorySort,
  filteredConversations,
  loadConversations,
  loadConversation,
  historyAction,
}) {
  const [page, setPage] = useState(1);

  const rows = useMemo(() => {
    const start = (page - 1) * PAGE_SIZE;
    return filteredConversations.slice(start, start + PAGE_SIZE);
  }, [filteredConversations, page]);

  const totalPages = Math.max(
    1,
    Math.ceil(filteredConversations.length / PAGE_SIZE)
  );

  return (
    <>
      <input
        className="mb-3 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-red-500"
        placeholder="Search title, ID, status..."
        value={historySearch}
        onChange={(e) => setHistorySearch(e.target.value)}
      />

      <div className="mb-3 grid grid-cols-1 gap-2 sm:grid-cols-3">
        <button
          type="button"
          onClick={loadConversations}
          className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500 hover:bg-slate-800"
        >
          Refresh
        </button>

        <select
          value={historyFilter}
          onChange={(e) => setHistoryFilter(e.target.value)}
          className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500"
        >
          <option value="all">All</option>
          <option value="pinned">Pinned</option>
          <option value="highlighted">Starred</option>
          <option value="planned">Planned</option>
        </select>

        <select
          value={historySort}
          onChange={(e) => setHistorySort(e.target.value)}
          className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500"
        >
          <option value="recent">Recent</option>
          <option value="oldest">Oldest</option>
          <option value="planned">Planned</option>
        </select>
      </div>

      {historyLoading ? (
        <p className="text-sm text-slate-400">Loading history...</p>
      ) : (
        <div className="space-y-3">

          <SidebarPagination
            page={page}
            totalPages={totalPages}
            setPage={setPage}
          />

          {rows.map((conv) => {
            const title = getWorkflowTitle(conv);

            const badges = [];

            if (conv.is_pinned) {
              badges.push({
                label: "Pinned",
                className:
                  "rounded-full bg-slate-800 px-2 py-1 text-[10px] uppercase text-slate-300",
              });
            }

            if (conv.is_highlighted) {
              badges.push({
                label: "Starred",
                className:
                  "rounded-full bg-amber-950 px-2 py-1 text-[10px] uppercase text-amber-300",
              });
            }

            return (
              <IncidentCard
                key={conv.conversation_id}
                variant="history"
                title={title}
                badges={badges}
                subtitle={`${(conv.status || "unknown").replaceAll(
                  "_",
                  " "
                )} · ID ${getWorkflowDisplayId(conv)}`}
                meta={
                  conv.updated_at
                    ? `Updated ${new Date(conv.updated_at).toLocaleString()}`
                    : ""
                }
                onClick={() => loadConversation(conv.conversation_id)}
                actions={
                  <>
                    <button
                      type="button"
                      onClick={() =>
                        historyAction(conv.is_pinned ? "unpin" : "pin", conv)
                      }
                      className="rounded-lg border border-slate-700 px-2 py-1 text-xs transition hover:bg-slate-800"
                    >
                      {conv.is_pinned ? "Unpin" : "Pin"}
                    </button>

                    <button
                      type="button"
                      onClick={() =>
                        historyAction(
                          conv.is_highlighted ? "unhighlight" : "highlight",
                          conv
                        )
                      }
                      className="rounded-lg border border-slate-700 px-2 py-1 text-xs transition hover:bg-slate-800"
                    >
                      {conv.is_highlighted ? "Unstar" : "Star"}
                    </button>

                    <button
                      type="button"
                      onClick={() => historyAction("delete", conv)}
                      className="rounded-lg border border-red-900 px-2 py-1 text-xs text-red-300 transition hover:bg-red-950"
                    >
                      Delete
                    </button>
                  </>
                }
              />
            );
          })}

          {!filteredConversations.length && (
            <p className="text-sm text-slate-500">No incident found.</p>
          )}
        </div>
      )}
    </>
  );
}