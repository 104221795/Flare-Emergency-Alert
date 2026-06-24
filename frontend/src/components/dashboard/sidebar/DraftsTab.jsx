"use client";

import { useMemo, useState } from "react";
import SidebarPagination from "./SidebarPagination";
import IncidentCard from "./IncidentCard";

const PAGE_SIZE = 3;

export default function DraftsTab({
  resumeQueue,
  setResumeQueue,
  loadResumeQueue,
  loadConversation,
}) {
  const [page, setPage] = useState(1);
  const [queueSearch, setQueueSearch] = useState("");
  const [queueSort, setQueueSort] = useState("recent");

  const filteredRows = useMemo(() => {
    let items = [...resumeQueue];

    const query = queueSearch.trim().toLowerCase();

    if (query) {
      items = items.filter((item) =>
        String(item.title || "").toLowerCase().includes(query)
      );
    }

    items.sort((a, b) => {
      const aDate = new Date(a.updated_at || 0).getTime();
      const bDate = new Date(b.updated_at || 0).getTime();

      return queueSort === "oldest" ? aDate - bDate : bDate - aDate;
    });

    return items;
  }, [resumeQueue, queueSearch, queueSort]);

  const rows = useMemo(() => {
    const start = (page - 1) * PAGE_SIZE;
    return filteredRows.slice(start, start + PAGE_SIZE);
  }, [filteredRows, page]);

  const totalPages = Math.max(1, Math.ceil(filteredRows.length / PAGE_SIZE));

  return (
    <>
      <div className="mb-3 space-y-2">
        <input
          className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-amber-500"
          placeholder="Search unsent drafts..."
          value={queueSearch}
          onChange={(e) => {
            setQueueSearch(e.target.value);
            setPage(1);
          }}
        />

        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={loadResumeQueue}
            className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500 hover:bg-slate-800"
          >
            Refresh
          </button>
          <select
            value={queueSort}
            onChange={(e) => {
              setQueueSort(e.target.value);
              setPage(1);
            }}
            className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500"
          >
            <option value="recent">Recent</option>
            <option value="oldest">Oldest</option>
          </select>
        </div>
      </div>

      <div className="space-y-3">
        <SidebarPagination
          page={page}
          totalPages={totalPages}
          setPage={setPage}
        />

        {rows.map((item) => {
          const title =
            item.title ||
            `Incident ${String(item.conversation_id).slice(0, 8)}`;

          return (
            <IncidentCard
              key={item.conversation_id}
              variant="draft"
              title={title}
              subtitle={`${
                item.stage === "translation_ready"
                  ? "Ready to Send"
                  : "Draft Ready"
              } · ID ${String(item.conversation_id).slice(0, 8)}`}
              meta={
                item.updated_at
                  ? `Updated ${new Date(item.updated_at).toLocaleString()}`
                  : ""
              }
              onClick={() => loadConversation(item.conversation_id)}
              actions={
                <>
                  <button
                    type="button"
                    onClick={() => loadConversation(item.conversation_id)}
                    className="rounded-lg bg-amber-500 px-3 py-1 text-xs font-semibold text-black transition hover:scale-[1.02] hover:bg-amber-400"
                  >
                    Resume
                  </button>

                  <button
                    type="button"
                    onClick={() =>
                      setResumeQueue((prev) =>
                        prev.filter(
                          (x) => x.conversation_id !== item.conversation_id
                        )
                      )
                    }
                    className="rounded-lg border border-amber-700 px-3 py-1 text-xs text-amber-200 transition hover:border-amber-500 hover:bg-amber-950"
                  >
                    Dismiss
                  </button>
                </>
              }
            />
          );
        })}

        {!filteredRows.length && (
          <p className="text-sm text-slate-500">
            No unfinished unsent drafts.
          </p>
        )}
      </div>
    </>
  );
}