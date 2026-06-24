"use client";

import MonitorMetricGrid from "@/components/monitor/MonitorMetricGrid";
import LatencyCards from "@/components/monitor/LatencyCards";
import ChannelReliabilityPanel from "@/components/monitor/ChannelReliabilityPanel";
import WorkflowPerformanceTable from "@/components/monitor/WorkflowPerformanceTable";
import PlatformHealthPanel from "@/components/monitor/PlatformHealthPanel";
import RecentEventsPanel from "@/components/monitor/RecentEventsPanel";

export default function MonitorAnalyticsSection({
  summary,
  channels,
  incidents,
  platforms,
  recentLogs,
}) {
  return (
    <>
      <MonitorMetricGrid summary={summary} />

      <LatencyCards summary={summary} />

      <ChannelReliabilityPanel channels={channels} />

      <WorkflowPerformanceTable incidents={incidents} />

      <section className="grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
        <PlatformHealthPanel platforms={platforms} />
        <RecentEventsPanel logs={recentLogs} />
      </section>
    </>
  );
}