import { Database } from "lucide-react";

export default function EmptyState({ title, description }) {
  return (
    <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950/80 p-6 text-center">
      <Database className="mx-auto text-slate-500" size={28} />
      <h3 className="mt-3 font-semibold text-white">{title}</h3>
      <p className="mt-1 text-sm text-slate-400">{description}</p>
    </div>
  );
}