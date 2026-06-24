"use client";

function SkeletonBox({ className = "" }) {
  return (
    <div
      aria-hidden="true"
      className={`rounded-2xl border border-slate-800 bg-slate-900 ${className}`}
    />
  );
}

export function OperationalPanelSkeleton({ className = "h-40" }) {
  return <SkeletonBox className={className} />;
}

export function MonitorSkeleton() {
  return (
    <div className="space-y-5">
      <SkeletonBox className="h-28" />
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <SkeletonBox className="h-28" />
        <SkeletonBox className="h-28" />
        <SkeletonBox className="h-28" />
        <SkeletonBox className="h-28" />
      </div>
      <SkeletonBox className="h-72" />
    </div>
  );
}

export function HistorySkeleton() {
  return (
    <div className="grid gap-4 lg:grid-cols-[340px_1fr]">
      <SkeletonBox className="h-[520px]" />
      <SkeletonBox className="h-[520px]" />
    </div>
  );
}

export function AdminSkeleton() {
  return (
    <div className="space-y-6">
      <SkeletonBox className="h-16" />
      <SkeletonBox className="h-[520px]" />
    </div>
  );
}