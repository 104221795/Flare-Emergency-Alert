"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { RefreshCw } from "lucide-react";

import { api } from "@/lib/api";
import { getCurrentUser } from "@/lib/auth";
import {
  buildWorkflowPreview,
  formatHistoryDate,
  getWorkflowDisplayId,
  getWorkflowSortTime,
  getWorkflowTitle,
} from "@/lib/historyWorkflow";
import AppShell from "@/components/layout/AppShell";
import { buildPreviewContent } from "@/components/dashboard/dispatch/dispatchUtils";
import {
  HistorySkeleton,
  OperationalPanelSkeleton,
} from "@/components/ui/OperationalSkeletons";

import DispatchPreviewPanel from "@/components/dashboard/dispatch/DispatchPreviewPanel";
import IncidentCard from "@/components/dashboard/sidebar/IncidentCard";
import SidebarPagination from "@/components/dashboard/sidebar/SidebarPagination";

const PAGE_SIZE = 4;

export default function HistoryPage() {
  const router = useRouter();

  const [authChecked, setAuthChecked] = useState(false);
  const [conversations, setConversations] = useState([]);
  const [selectedWorkflow, setSelectedWorkflow] = useState(null);

  const [search, setSearch] = useState("");
  const [historySort, setHistorySort] = useState("recent");
  const [historyPage, setHistoryPage] = useState(1);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingWorkflow, setLoadingWorkflow] = useState(false);
  const [error, setError] = useState("");

  const [channelTab, setChannelTab] = useState("email");
  const [languageTab, setLanguageTab] = useState("all");

  const openWorkflow = useCallback(async (conversationId) => {
    setError("");
    setLoadingWorkflow(true);

    try {
      const workflow = await api.getConversation(conversationId);
      setSelectedWorkflow(workflow);
      setChannelTab("email");
      setLanguageTab("all");
    } catch (err) {
      setError(err.message || "Failed to load generated message.");
    } finally {
      setLoadingWorkflow(false);
    }
  }, []);

  const loadHistory = useCallback(async () => {
    setError("");
    setLoadingList(true);

    try {
      const rows = await api.getConversations();
      const activeRows = (rows || []).filter(
        (row) =>
          !row.is_deleted &&
          String(row.status || "").toLowerCase() === "sent"
      );

      setConversations(activeRows);

      if (activeRows.length) {
        await openWorkflow(activeRows[0].conversation_id);
      } else {
        setSelectedWorkflow(null);
      }
    } catch (err) {
      setError(err.message || "Failed to load message history.");
    } finally {
      setLoadingList(false);
    }
  }, [openWorkflow]);

  useEffect(() => {
    const user = getCurrentUser();

    if (!user) {
      router.replace("/");
      return;
    }

    setAuthChecked(true);
    loadHistory();
  }, [loadHistory, router]);

  const filteredConversations = useMemo(() => {
    const query = search.trim().toLowerCase();

    return conversations
      .map((conversation) => ({
        conversation,
        sortTime: getWorkflowSortTime(conversation),
      }))
      .filter(({ conversation }) => {
        if (!query) return true;

        return (
          String(conversation.title || "").toLowerCase().includes(query) ||
          String(conversation.status || "").toLowerCase().includes(query) ||
          String(conversation.conversation_id || "").toLowerCase().includes(query) ||
          String(conversation.correlation_id || "").toLowerCase().includes(query)
        );
      })
      .sort((a, b) => {
        if (historySort === "oldest") {
          return a.sortTime - b.sortTime;
        }

        return b.sortTime - a.sortTime;
      })
      .map(({ conversation }) => conversation);
  }, [conversations, search, historySort]);

  const totalHistoryPages = Math.max(
    1,
    Math.ceil(filteredConversations.length / PAGE_SIZE)
  );

  const currentHistoryPage = Math.min(
    historyPage,
    totalHistoryPages
  );

  const pagedConversations = useMemo(() => {
    const start = (currentHistoryPage - 1) * PAGE_SIZE;

    return filteredConversations.slice(
      start,
      start + PAGE_SIZE
    );
  }, [filteredConversations, currentHistoryPage]);

  useEffect(() => {
    setHistoryPage(1);
  }, [search, historySort]);

  const workflow = useMemo(
    () => buildWorkflowPreview(selectedWorkflow),
    [selectedWorkflow]
  );

  const translations = useMemo(
    () => workflow.translations || {},
    [workflow.translations]
  );
  
  const languageTabs = useMemo(() => {
    const translatedLanguages = Object.keys(translations);

    return translatedLanguages.length
      ? ["all", "english", ...translatedLanguages]
      : ["english"];
}, [translations]);

  const channelTabs = useMemo(
    () =>
      workflow.planned_platforms?.length
        ? workflow.planned_platforms
        : ["email"],
    [workflow.planned_platforms]
  );

  const previewContent = buildPreviewContent(workflow, languageTab);

  useEffect(() => {
    if (!channelTabs.includes(channelTab)) {
      setChannelTab(channelTabs[0] || "email");
    }
  }, [channelTabs, channelTab]);

  useEffect(() => {
    if (!languageTabs.includes(languageTab)) {
      setLanguageTab(languageTabs[0]);
    }
  }, [languageTabs, languageTab]);

  if (!authChecked) {
    return (
      <AppShell>
        <section className="mx-auto w-full max-w-7xl space-y-5 px-3 pb-8 sm:px-4 lg:px-6">
          <HistorySkeleton />
        </section>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <section className="mx-auto w-full max-w-7xl space-y-5 px-3 pb-8 sm:px-4 lg:px-6">
        <div className="flex flex-col gap-4 rounded-3xl border border-slate-800 bg-slate-900 p-4 shadow-xl shadow-black/10 sm:flex-row sm:items-center sm:justify-between sm:p-5">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-slate-400">
              Generated Message Archive
            </p>

            <h1 className="mt-2 text-2xl font-black tracking-tight text-white sm:text-3xl">
              Message History
            </h1>

            <p className="mt-1 max-w-3xl text-sm text-slate-400">
              Review previously generated emergency messages without exposing operational controls.
            </p>
          </div>

          <button
            onClick={loadHistory}
            disabled={loadingList}
            className="flex w-full items-center justify-center gap-2 rounded-2xl bg-red-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-red-950/30 transition hover:bg-red-500 disabled:opacity-60 sm:w-auto"
          >
            <RefreshCw size={16} className={loadingList ? "animate-spin" : ""} />
            {loadingList ? "Refreshing..." : "Refresh History"}
          </button>
        </div>

        {error && (
          <div className="rounded-2xl border border-red-900 bg-red-950/50 p-4 text-red-200">
            {error}
          </div>
        )}

        <div className="grid gap-4 lg:grid-cols-[340px_1fr]">
          <aside className="rounded-2xl border border-slate-800 bg-slate-900 p-4">
            <div className="flex items-center justify-between gap-3">
              <h2 className="text-lg font-semibold">History</h2>

              <span className="rounded-full border border-slate-700 px-2 py-1 text-xs text-slate-400">
                {filteredConversations.length}
              </span>
            </div>

            <input
              className="mt-4 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-red-500"
              placeholder="Search title, ID, status..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />

            <div className="mt-3">
              <select
                value={historySort}
                onChange={(event) => setHistorySort(event.target.value)}
                className="w-full cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm transition hover:border-slate-500"
              >
                <option value="recent">Recent</option>
                <option value="oldest">Oldest</option>
              </select>
            </div>

            <div className="mt-4 space-y-3">
              {loadingList && (
                <div className="space-y-3">
                  <OperationalPanelSkeleton className="h-24" />
                  <OperationalPanelSkeleton className="h-24" />
                  <OperationalPanelSkeleton className="h-24" />
                </div>
              )}

              {!loadingList && (
                <>
                  <SidebarPagination
                    page={currentHistoryPage}
                    totalPages={totalHistoryPages}
                    setPage={setHistoryPage}
                  />

                  {pagedConversations.map((conversation) => {
                    const active =
                      selectedWorkflow?.conversation_id ===
                      conversation.conversation_id;

                    const badges = [];

                    if (conversation.is_pinned) {
                      badges.push({
                        label: "Pinned",
                        className:
                          "rounded-full bg-slate-800 px-2 py-1 text-[10px] uppercase text-slate-300",
                      });
                    }

                    if (conversation.is_highlighted) {
                      badges.push({
                        label: "Starred",
                        className:
                          "rounded-full bg-amber-950 px-2 py-1 text-[10px] uppercase text-amber-300",
                      });
                    }

                    return (
                      <div
                        key={conversation.conversation_id}
                        className={
                          active
                            ? "rounded-xl border border-red-700 bg-red-950/30"
                            : ""
                        }
                      >
                        <IncidentCard
                          variant="history"
                          title={getWorkflowTitle(conversation)}
                          badges={badges}
                          subtitle={`${(conversation.status || "unknown").replaceAll(
                            "_",
                            " "
                          )} · ID ${getWorkflowDisplayId(conversation)}`}
                          meta={
                            conversation.updated_at
                              ? `Updated ${formatHistoryDate(conversation.updated_at)}`
                              : ""
                          }
                          onClick={() => openWorkflow(conversation.conversation_id)}
                        />
                      </div>
                    );
                  })}

                  {!filteredConversations.length && (
                    <p className="text-sm text-slate-500">
                      No generated messages found.
                    </p>
                  )}
                </>
              )}
            </div>
          </aside>

          <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
            {!selectedWorkflow ? (
              <div className="rounded-2xl border border-slate-800 bg-slate-950 p-6 text-center text-sm text-slate-400">
                Select a generated message to preview it.
              </div>
            ) : loadingWorkflow ? (
              <OperationalPanelSkeleton className="h-96" />
            ) : (
              <>
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <h2 className="text-lg font-semibold">
                      {getWorkflowTitle(selectedWorkflow)}
                    </h2>

                    <p className="mt-1 text-sm text-slate-400">
                      ID {getWorkflowDisplayId(selectedWorkflow)}
                      {selectedWorkflow.updated_at
                        ? ` · Updated ${formatHistoryDate(selectedWorkflow.updated_at)}`
                        : ""}
                    </p>
                  </div>
                </div>

                {workflow.body ? (
                  <DispatchPreviewPanel
                    channelTabs={channelTabs}
                    channelTab={channelTab}
                    setChannelTab={setChannelTab}
                    languageTabs={languageTabs}
                    languageTab={languageTab}
                    setLanguageTab={setLanguageTab}
                    previewContent={previewContent}
                    hasEmail={channelTabs.includes("email")}
                  />
                ) : (
                  <div className="mt-4 rounded-2xl border border-amber-900 bg-amber-950/20 p-4 text-sm text-amber-200">
                    This workflow has no generated message content yet.
                  </div>
                )}
              </>
            )}
          </section>
        </div>
      </section>
    </AppShell>
  );
}
