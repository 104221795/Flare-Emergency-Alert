"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import dynamic from "next/dynamic";
import { RefreshCw } from "lucide-react";

import { api } from "@/lib/api";
import { getCurrentUser, isOperatorOrAdmin } from "@/lib/auth";
import AppShell from "@/components/layout/AppShell";

import {
  MonitorSkeleton,
  OperationalPanelSkeleton,
} from "@/components/ui/OperationalSkeletons";

import OperationalOverview from "@/components/monitor/OperationalOverview";

const MonitorAnalyticsSection = dynamic(
  () => import("@/components/monitor/MonitorAnalyticsSection"),
  {
    loading: () => (
      <div className="space-y-4">
        <OperationalPanelSkeleton className="h-32" />
        <OperationalPanelSkeleton className="h-32" />
        <OperationalPanelSkeleton className="h-64" />
        <OperationalPanelSkeleton className="h-72" />
      </div>
    ),
  }
);

export default function MonitorPage() {
  const router = useRouter();

  const [authChecked, setAuthChecked] = useState(false);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadMonitor() {
    setError("");
    setLoading(true);

    try {
      const result = await api.getMonitorSummary();
      setData(result);
    } catch (err) {
      setError(err.message || "Failed to load monitor dashboard");
    } finally {
      setLoading(false);
    }
  }

    useEffect(() => {
      const user = getCurrentUser();

      if (!user) {
        router.replace("/");
        return;
      }

      if (!isOperatorOrAdmin(user)) {
        router.replace("/history");
        return;
      }

      setAuthChecked(true);
      loadMonitor();
    }, [router]);

  const summary = data?.summary || {};
  const advanced = data?.advanced || {};
  const incidents = data?.incident_rows || [];
  const channels = data?.channel_rows || [];
  const platforms = data?.platform_health_rows || [];
  const recentLogs = data?.recent_logs || [];

  if (!authChecked) {
    return null;
  }

  return (
    <AppShell>
      <section className="mx-auto w-full max-w-7xl space-y-5 px-3 pb-8 sm:px-4 lg:px-6">
        <div className="flex flex-col gap-4 rounded-3xl border border-red-950 bg-slate-900 p-4 shadow-xl shadow-black/10 sm:flex-row sm:items-center sm:justify-between sm:p-5">
          <div>
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.2em] text-red-400">
              <span className="h-2.5 w-2.5 rounded-full bg-red-500" />
              Emergency Operations
            </div>

            <h1 className="mt-2 text-2xl font-black tracking-tight text-white sm:text-3xl">
              Monitor Dashboard
            </h1>

            <p className="mt-1 max-w-3xl text-sm text-slate-400">
              Live operational view for emergency alert drafting, translation,
              dispatch, fallback, and delivery health.
            </p>
          </div>

          <button
            onClick={loadMonitor}
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-2xl bg-red-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-red-950/30 transition hover:bg-red-500 disabled:opacity-60 sm:w-auto"
          >
            <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
            {loading ? "Refreshing..." : "Refresh Data"}
          </button>
        </div>

        {error && (
          <div className="rounded-2xl border border-red-900 bg-red-950/50 p-4 text-red-200">
            {error}
          </div>
        )}

        {!loading && !summary.total_incidents && (
          <div className="rounded-2xl border border-amber-900 bg-amber-950/20 p-4 text-sm text-amber-200">
            No dispatch data yet. Draft, translate, and dispatch an alert to
            populate monitor metrics.
          </div>
        )}

        {loading && !data ? (
          <MonitorSkeleton />
        ) : (
          <>
            <OperationalOverview summary={summary} advanced={advanced} />

            <MonitorAnalyticsSection
              summary={summary}
              channels={channels}
              incidents={incidents}
              platforms={platforms}
              recentLogs={recentLogs}
            />
          </>
        )}
      </section>
    </AppShell>
  );
}