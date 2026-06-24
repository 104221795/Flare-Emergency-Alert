"use client";

import { useState } from "react";

import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { isOperatorOrAdmin } from "@/lib/auth";

import useDashboardState from "@/hooks/useDashboardState";
import useDashboardActions from "@/hooks/useDashboardActions";

import AppShell from "@/components/layout/AppShell";
import Sidebar from "@/components/dashboard/sidebar/Sidebar";
import CreateAlertForm from "@/components/dashboard/CreateAlertForm";
import DraftReview from "@/components/dashboard/DraftReview";


import {
  LANGUAGE_OPTIONS,
  LANG_LABELS,
  emptyWorkflow,
  buildWorkflowAlerts,
} from "@/lib/workflow";

import TranslationReview from "@/components/dashboard/TranslationReview";
import DispatchPanel from "@/components/dashboard/dispatch/DispatchPanel";

export default function DashboardPage() {
  const {
    user,
    incidentType,
    setIncidentType,
    details,
    setDetails,

    recipientScope,
    setRecipientScope,
    recipientOptions,

    languages,
    setLanguages,
    workflow,
    setWorkflow,

    historySearch,
    setHistorySearch,
    historyFilter,
    setHistoryFilter,
    historySort,
    setHistorySort,
    showDeleted,
    setShowDeleted,

    loadingAction,
    setLoadingAction,
    historyLoading,

    error,
    setError,
    notice,
    setNotice,
    dispatchNotice,
    setDispatchNotice,

    conversations,
    filteredConversations,

    loadConversations,

    resumeQueue,
    setResumeQueue,
    loadResumeQueue,
  } = useDashboardState();

  const {
    runWorkflow,
    loadConversation,
    regenerateTranslation,
    proceedToTranslation,
    runDryRunSend,
    approveAndSend,
    historyAction,
  } = useDashboardActions({
    incidentType,
    details,
    setDetails,
    recipientScope,
    recipientOptions,
    languages,
    workflow,
    setWorkflow,
    setLoadingAction,
    setError,
    setNotice,
    setDispatchNotice,
    loadConversations,
  });

  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [touchStartX, setTouchStartX] = useState(null);
  const shouldReduceMotion = useReducedMotion();

  if (!user) return null;

  if (!isOperatorOrAdmin(user)) return null;

  return (
    <AppShell onOpenSidebar={() => setSidebarOpen(true)}>
      <div className="bg-slate-950 text-slate-100">
        <div className="mx-auto grid max-w-7xl gap-4 p-3 sm:p-4 min-[1103px]:grid-cols-[320px_1fr]">
          <div className="hidden min-[1103px]:block">
            <Sidebar
              historyLoading={historyLoading}
              historySearch={historySearch}
              setHistorySearch={setHistorySearch}
              historyFilter={historyFilter}
              setHistoryFilter={setHistoryFilter}
              historySort={historySort}
              setHistorySort={setHistorySort}
              showDeleted={showDeleted}
              setShowDeleted={setShowDeleted}
              filteredConversations={filteredConversations}
              conversations={conversations}
              loadConversations={loadConversations}
              loadConversation={loadConversation}
              historyAction={historyAction}

              resumeQueue={resumeQueue}
              setResumeQueue={setResumeQueue}
              loadResumeQueue={loadResumeQueue}
            />
          </div>

          <section className="order-1 space-y-4 lg:order-2">
            {error && (
              <div className="rounded-xl border border-red-900 bg-red-950/50 p-4 text-red-200" role="alert">
                {error}
              </div>
            )}

            {notice && (
              <div className="rounded-xl border border-emerald-900 bg-emerald-950/40 p-4 text-emerald-200" role="status" aria-live="polite">
                {notice}
              </div>
            )}

            <CreateAlertForm
              incidentType={incidentType}
              setIncidentType={setIncidentType}
              details={details}
              setDetails={setDetails}
              loadingAction={loadingAction}
              onSubmit={runWorkflow}
            />

            <DraftReview
              workflow={workflow}
              setWorkflow={setWorkflow}
              alerts={buildWorkflowAlerts(workflow)}
              proceedToTranslation={proceedToTranslation}
              loadingAction={loadingAction}
              languages={languages}
              setLanguages={setLanguages}
              languageOptions={LANGUAGE_OPTIONS}
            />

            <TranslationReview
              workflow={workflow}
              setWorkflow={setWorkflow}
              loadingAction={loadingAction}
              regenerateTranslation={regenerateTranslation}
              langLabels={LANG_LABELS}
            />
            
            <DispatchPanel
              workflow={workflow}
              loadingAction={loadingAction}
              recipientScope={recipientScope}
              setRecipientScope={setRecipientScope}
              recipientOptions={recipientOptions}
              dispatchNotice={dispatchNotice}
              runDryRunSend={runDryRunSend}
              approveAndSend={approveAndSend}
              clearWorkflow={() => setWorkflow(emptyWorkflow())}
              loadConversation={loadConversation}
              emptyWorkflow={emptyWorkflow}
            />
          </section>
        </div>
      </div>

      <AnimatePresence>
        {sidebarOpen && (
          <div className="fixed inset-0 z-50 min-[1103px]:hidden">
            <motion.div
              className="absolute inset-0 bg-black/60"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setSidebarOpen(false)}
            />

            <motion.div
              initial={shouldReduceMotion ? false : { x: "-100%" }}
              animate={{ x: 0 }}
              exit={shouldReduceMotion ? { opacity: 0 } : { x: "-100%" }}
              transition={{
                type: shouldReduceMotion ? "tween" : "spring",
                stiffness: 260,
                damping: 25,
                duration: shouldReduceMotion ? 0.01 : undefined,
              }}
              className="absolute left-0 top-0 h-full w-80 max-w-[85vw] overflow-y-auto border-r border-slate-800 bg-slate-950 p-3 shadow-2xl"
              onTouchStart={(e) => setTouchStartX(e.touches[0].clientX)}
              onTouchEnd={(e) => {
                if (touchStartX !== null) {
                  const delta = e.changedTouches[0].clientX - touchStartX;
                  if (delta < -50) {
                    setSidebarOpen(false);
                  }
                }
                setTouchStartX(null);
              }}
            >
              <Sidebar
                historyLoading={historyLoading}
                historySearch={historySearch}
                setHistorySearch={setHistorySearch}
                historyFilter={historyFilter}
                setHistoryFilter={setHistoryFilter}
                historySort={historySort}
                setHistorySort={setHistorySort}
                showDeleted={showDeleted}
                setShowDeleted={setShowDeleted}
                filteredConversations={filteredConversations}
                conversations={conversations}
                loadConversations={loadConversations}
                loadConversation={(conversation) => {
                  loadConversation(conversation);
                  setSidebarOpen(false);
                }}
                historyAction={historyAction}
                resumeQueue={resumeQueue}
                setResumeQueue={setResumeQueue}
                loadResumeQueue={loadResumeQueue}
              />
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </AppShell>
  );
}
