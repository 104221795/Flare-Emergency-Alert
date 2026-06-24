"use client";

import { useMemo, useState } from "react";
import { api } from "@/lib/api";

export default function RecipientTable({
  recipients,
  startEdit,
  toggleRecipient,
  refreshRecipients,
}) {
  const [search, setSearch] =
    useState("");
  const [cleanupLoading, setCleanupLoading] =
    useState(false);
  const [cleanupMessage, setCleanupMessage] =
    useState("");
  const [cleanupError, setCleanupError] =
    useState("");

  const [activeFilter, setActiveFilter] =
    useState("active");

  const [
    departmentFilter,
    setDepartmentFilter,
  ] = useState("all");

  const [sortBy, setSortBy] =
    useState("name");

  const [
    pendingDeactivate,
    setPendingDeactivate,
  ] = useState(null);

  const departments = useMemo(() => {
    return Array.from(
      new Set(
        recipients
          .map((r) => r.department)
          .filter(Boolean)
      )
    ).sort();
  }, [recipients]);

  const filteredRecipients =
    useMemo(() => {
      const q = search
        .trim()
        .toLowerCase();

      let rows = recipients.filter(
        (r) => {
          if (
            activeFilter ===
              "active" &&
            !r.is_active
          )
            return false;

          if (
            activeFilter ===
              "inactive" &&
            r.is_active
          )
            return false;

          if (
            departmentFilter !==
              "all" &&
            r.department !==
              departmentFilter
          ) {
            return false;
          }

          if (!q) return true;

          return (
            String(
              r.name || ""
            )
              .toLowerCase()
              .includes(q) ||
            String(
              r.email || ""
            )
              .toLowerCase()
              .includes(q) ||
            String(
              r.department || ""
            )
              .toLowerCase()
              .includes(q)
          );
        }
      );

      rows.sort((a, b) => {
        if (
          sortBy ===
          "department"
        ) {
          return String(
            a.department || ""
          ).localeCompare(
            String(
              b.department || ""
            )
          );
        }

        return String(
          a.name || ""
        ).localeCompare(
          String(b.name || "")
        );
      });

      return rows;
    }, [
      recipients,
      search,
      activeFilter,
      departmentFilter,
      sortBy,
    ]);

  return (
    <>
      <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
        <div className="flex items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold">
              Recipient Database
            </h2>
            {cleanupMessage && (
              <p className="mt-1 text-sm text-emerald-300">
                {cleanupMessage}
              </p>
            )}
            {cleanupError && (
              <p className="mt-1 text-sm text-red-300">
                {cleanupError}
              </p>
            )}
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              onClick={refreshRecipients}
              className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 cursor-pointer"
            >
              Refresh
            </button>

            <button
              onClick={async () => {
                setCleanupMessage("");
                setCleanupError("");
                setCleanupLoading(true);
                try {
                  const response = await api.cleanupDuplicateRecipients();
                  setCleanupMessage(
                    response.message ||
                      `Removed ${response.removed} duplicate(s).`
                  );
                  await refreshRecipients();
                } catch (err) {
                  setCleanupError(err.message || "Cleanup failed.");
                } finally {
                  setCleanupLoading(false);
                }
              }}
              disabled={cleanupLoading}
              className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 cursor-pointer disabled:opacity-50"
            >
              {cleanupLoading ? "Cleaning..." : "Clean duplicates"}
            </button>
          </div>
        </div>

        <p className="text-sm text-slate-400">
          Showing{" "}
          {
            filteredRecipients.length
          }{" "}
          of {recipients.length}
        </p>

        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <input
            value={search}
            onChange={(e) =>
              setSearch(
                e.target.value
              )
            }
            placeholder="Search..."
            className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3"
          />

          <select
            value={activeFilter}
            onChange={(e) =>
              setActiveFilter(
                e.target.value
              )
            }
            className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 cursor-pointer"
          >
            <option value="active">
              Active only
            </option>

            <option value="all">
              All
            </option>

            <option value="inactive">
              Inactive only
            </option>
          </select>

          <select
            value={
              departmentFilter
            }
            onChange={(e) =>
              setDepartmentFilter(
                e.target.value
              )
            }
            className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 cursor-pointer"
          >
            <option value="all">
              All departments
            </option>

            {departments.map(
              (dep) => (
                <option
                  key={dep}
                  value={dep}
                >
                  {dep}
                </option>
              )
            )}
          </select>

          <select
            value={sortBy}
            onChange={(e) =>
              setSortBy(
                e.target.value
              )
            }
            className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 cursor-pointer"
          >
            <option value="name">
              Name
            </option>

            <option value="department">
              Department
            </option>
          </select>
        </div>

        <div className="mt-5 space-y-3">
          {filteredRecipients.map(
            (row) => (
              <div
                key={row.id}
                className="rounded-xl border border-slate-800 bg-slate-950 p-4"
              >
                <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
                  <div>
                    <p className="font-semibold">
                      {row.name}
                    </p>

                    <p className="text-sm text-slate-400">
                      {row.email ||
                        "No email"}
                    </p>
                  </div>

                  <div className="flex gap-2">
                    <button
                      onClick={() =>
                        startEdit(
                          row
                        )
                      }
                      className="rounded-lg border border-slate-700 px-3 py-2 text-sm hover:bg-slate-800 cursor-pointer"
                    >
                      Edit
                    </button>

                    <button
                      onClick={() => {
                        if (
                          row.is_active
                        ) {
                          setPendingDeactivate(
                            row
                          );
                        } else {
                          toggleRecipient(
                            row.id
                          );
                        }
                      }}
                      className={`rounded-lg px-3 py-2 text-sm font-medium cursor-pointer ${
                        row.is_active
                          ? "bg-red-950 text-red-300 hover:bg-red-900"
                          : "bg-emerald-950 text-emerald-300 hover:bg-emerald-900"
                      }`}
                    >
                      {row.is_active
                        ? "Deactivate"
                        : "Activate"}
                    </button>
                  </div>
                </div>
              </div>
            )
          )}
        </div>
      </div>

      {pendingDeactivate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
          <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl">
            <h2 className="text-lg font-semibold">
              Deactivate Recipient?
            </h2>

            <p className="mt-2 text-sm text-slate-400">
              {
                pendingDeactivate.name
              }{" "}
              will no longer receive
              emergency alerts.
            </p>

            <div className="mt-6 flex justify-end gap-3">
              <button
                onClick={() =>
                  setPendingDeactivate(
                    null
                  )
                }
                className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 cursor-pointer"
              >
                Cancel
              </button>

              <button
                onClick={() => {
                  toggleRecipient(
                    pendingDeactivate.id
                  );
                  setPendingDeactivate(
                    null
                  );
                }}
                className="rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold hover:bg-red-500 cursor-pointer"
              >
                Deactivate
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}