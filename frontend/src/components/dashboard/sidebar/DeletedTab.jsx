"use client";

import { useMemo, useState } from "react";
import SidebarPagination from "./SidebarPagination";
import IncidentCard from "./IncidentCard";

const PAGE_SIZE = 3;

export default function DeletedTab({
  historySearch,
  setHistorySearch,
  historySort,
  setHistorySort,
  conversations,
  loadConversations,
  historyAction,
}) {
  const [page, setPage] = useState(1);

  const deletedRows = useMemo(() => {
    const query = historySearch.trim().toLowerCase();

    let items = [...conversations].filter(
      (conv) =>
        conv.is_deleted ||
        conv.status === "deleted"
    );

    if (query) {
      items = items.filter((conv) =>
        String(
          conv.title ||
            conv.conversation_id ||
            ""
        )
          .toLowerCase()
          .includes(query)
      );
    }

    items.sort((a, b) => {
      const aDate = new Date(
        a.updated_at || 0
      ).getTime();

      const bDate = new Date(
        b.updated_at || 0
      ).getTime();

      return historySort === "oldest"
        ? aDate - bDate
        : bDate - aDate;
    });

    return items;
  }, [
    conversations,
    historySearch,
    historySort,
  ]);

  const rows = useMemo(() => {
    const start =
      (page - 1) * PAGE_SIZE;

    return deletedRows.slice(
      start,
      start + PAGE_SIZE
    );
  }, [deletedRows, page]);

  const totalPages = Math.max(
    1,
    Math.ceil(
      deletedRows.length / PAGE_SIZE
    )
  );

  return (
    <>
      <input
        className="mb-3 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-red-500"
        placeholder="Search deleted..."
        value={historySearch}
        onChange={(e) => {
          setHistorySearch(
            e.target.value
          );
          setPage(1);
        }}
      />

      <div className="mb-3 grid grid-cols-2 gap-2">
        <button
          type="button"
          onClick={loadConversations}
          className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500 hover:bg-slate-800"
        >
          Refresh
        </button>

        <select
          value={historySort}
          onChange={(e) => {
            setHistorySort(
              e.target.value
            );
            setPage(1);
          }}
          className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500"
        >
          <option value="recent">
            Recent
          </option>
          <option value="oldest">
            Oldest
          </option>
        </select>
      </div>

      <div className="space-y-3">
        <SidebarPagination
          page={page}
          totalPages={totalPages}
          setPage={setPage}
        />

        {rows.map((conv) => (
          <IncidentCard
            key={conv.conversation_id}
            variant="deleted"
            title={
              conv.title ||
              `Incident ${String(
                conv.conversation_id
              ).slice(0, 8)}`
            }
            badges={[
              {
                label: "Deleted",
                className:
                  "rounded-full bg-red-950 px-2 py-1 text-[10px] uppercase text-red-300",
              },
            ]}
            subtitle={`ID ${String(
              conv.conversation_id
            ).slice(0, 8)}`}
            meta={
              conv.updated_at
                ? `Updated ${new Date(
                    conv.updated_at
                  ).toLocaleString()}`
                : ""
            }
            onClick={() => {}}
            actions={
              <button
                type="button"
                onClick={() =>
                  historyAction(
                    "restore",
                    conv
                  )
                }
                className="rounded-lg border border-slate-700 px-3 py-1 text-xs transition hover:bg-slate-800"
              >
                Restore
              </button>
            }
          />
        ))}

        {!deletedRows.length && (
          <p className="text-sm text-slate-500">
            No deleted incidents.
          </p>
        )}
      </div>
    </>
  );
}