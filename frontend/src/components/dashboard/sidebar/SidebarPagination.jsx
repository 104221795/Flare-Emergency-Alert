export default function SidebarPagination({
  page,
  totalPages,
  setPage,
}) {
  return (
    <div className="mt-4 flex items-center justify-between text-xs text-slate-400">
      <button
        disabled={page === 1}
        onClick={() =>
          setPage((p) =>
            Math.max(1, p - 1)
          )
        }
        className="rounded-lg border border-slate-700 px-2 py-1 transition hover:border-slate-500 hover:bg-slate-800 disabled:opacity-40"
      >
        Prev
      </button>

      <span>
        Page {page} / {totalPages}
      </span>

      <button
        disabled={page === totalPages}
        onClick={() =>
          setPage((p) =>
            Math.min(
              totalPages,
              p + 1
            )
          )
        }
        className="rounded-lg border border-slate-700 px-2 py-1 transition hover:border-slate-500 hover:bg-slate-800 disabled:opacity-40"
      >
        Next
      </button>
    </div>
  );
}