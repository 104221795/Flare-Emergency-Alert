"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  getCurrentUser,
  isOperatorOrAdmin,
  isSuperAdmin,
} from "@/lib/auth";
import AppShell from "@/components/layout/AppShell";

import { motion, AnimatePresence, useReducedMotion } from "framer-motion";

import useAdminRecipients from "@/hooks/useAdminRecipients";

import AdminTabs from "@/components/admin/AdminTabs";
import ImportExportTab from "@/components/admin/ImportExportTab";
import DataQualityTab from "@/components/admin/DataQualityTab";
import TestContactTab from "@/components/admin/TestContactTab";
import RecipientForm from "@/components/admin/RecipientForm";
import RecipientTable from "@/components/admin/RecipientTable";
import AdminAccountsTab from "@/components/admin/AdminAccountsTab";
import AuditLogTable from "@/components/admin/AuditLogTable";
import { AdminSkeleton } from "@/components/ui/OperationalSkeletons";



export default function AdminPage() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const shouldReduceMotion = useReducedMotion();

  const router = useRouter();
  const [authChecked, setAuthChecked] = useState(false);

  useEffect(() => {
    const user = getCurrentUser();

    if (!user) {
      router.replace("/");
      return;
    }

    if (!isSuperAdmin(user)) {
      router.replace(
        isOperatorOrAdmin(user)
          ? "/monitor"
          : "/history"
      );
      return;
    }

    setAuthChecked(true);
  }, [router]);

  const [tab, setTab] = useState("add");

  const admin = useAdminRecipients();

  if (!authChecked) {
    return (
      <AppShell>
        <div className="bg-slate-950 p-6 text-slate-100">
          <div className="mx-auto max-w-7xl">
            <AdminSkeleton />
          </div>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell onOpenSidebar={() => setSidebarOpen(true)}>
      <div className="bg-slate-950 p-6 text-slate-100">
        <div className="mx-auto max-w-7xl space-y-6">
          <div className="rounded-3xl border border-amber-950 bg-slate-900 p-5 shadow-xl shadow-black/10">
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-amber-400">
              Restricted Administrative Access
            </p>

            <h1 className="mt-2 text-2xl font-black tracking-tight text-white sm:text-3xl">
              Admin Dashboard
            </h1>

            <p className="mt-1 max-w-3xl text-sm text-slate-400">
              Manage recipients, imports, audit records, data quality, and administrator accounts. Keep operational data accurate before an emergency send.
            </p>
          </div>

          <div className="hidden min-[1103px]:block">
            <AdminTabs tab={tab} setTab={setTab} />
          </div>
          

          <div className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
            {tab === "add" && (
              <RecipientForm
                  form={admin.form}
                  setForm={admin.setForm}
                  saving={admin.saving}
                  editing={admin.editing}
                  notice={admin.notice}
                  error={admin.error}
                  onCancel={() => {
                  admin.startCreate();
                  }}
                  saveForm={async () => {
                  const success = await admin.saveForm();
                  if (success) {
                    setTab("database");
                  }
                  }}
              />
            )}

            {tab === "database" && (
              <RecipientTable
                  recipients={admin.recipients}
                  startEdit={(row) => {
                  admin.startEdit(row);
                  setTab("add");
                  }}
                  toggleRecipient={admin.toggleRecipient}
                  refreshRecipients={admin.loadAll}
              />
            )}

            {tab === "audit" && (
              <AuditLogTable />
            )}

            {tab === "import" && (
              <ImportExportTab
                recipients={admin.recipients}
                onImported={admin.loadAll}
              />
            )}

            {tab === "quality" && (
              <DataQualityTab
                  recipients={admin.recipients}
              />
            )}

            {tab === "test" && (
              <TestContactTab
                  recipients={admin.recipients}
              />
            )}

            {tab === "admins" && (
              <AdminAccountsTab />
            )}

          </div>
        </div>
      </div>

      <AnimatePresence>
        {sidebarOpen && (
          <div className="fixed inset-0 z-50 min-[1103px]:hidden">

            {/* FULL SCREEN OVERLAY */}
            <motion.div
              className="absolute inset-0 bg-black/60"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setSidebarOpen(false)}
            />

            {/* SIDEBAR ON TOP */}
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
              className="absolute left-0 top-0 h-full w-72 max-w-[85vw] bg-slate-950 border-r border-slate-800 shadow-2xl flex flex-col"
            >
              <div className="px-4 py-4 border-b border-slate-800">
                <p className="text-xs text-slate-500 uppercase">
                  Admin Navigation
                </p>
                <h2 className="text-lg font-semibold mt-1">
                  Admin Dashboard
                </h2>
              </div>

              <div className="p-4 mt-2">
                <AdminTabs
                  tab={tab}
                  setTab={(t) => {
                    setTab(t);
                    setSidebarOpen(false);
                  }}
                  vertical
                />
              </div>
            </motion.div>

          </div>
        )}
      </AnimatePresence>
    </AppShell>
  );
}
