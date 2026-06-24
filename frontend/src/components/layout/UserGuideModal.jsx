"use client";

import { useState, useEffect } from "react";
import { 
  BookOpen, 
  Send, 
  Languages, 
  Eye, 
  ShieldCheck, 
  Activity, 
  Users, 
  AlertTriangle,
  X 
} from "lucide-react";

/**
 * UserGuideModal
 * A high-end, interactive documentation component for the Flare platform.
 * Features: Tabbed navigation, clear visual hierarchy, and actionable safety tips.
 * I have introduced a step-based navigation system. Instead of a long, overwhelming list, users can toggle between sections. This makes the UI feel dynamic and professional.
 */
export default function UserGuideModal({ open, onClose }) {
  const [activeTab, setActiveTab] = useState("workflow");

  // Close on ESC key
  useEffect(() => {
    function handleEsc(e) {
      if (e.key === "Escape") onClose();
    }
    window.addEventListener("keydown", handleEsc);
    return () => window.removeEventListener("keydown", handleEsc);
  }, [onClose]);

  // Prevent background scroll when modal is open
  useEffect(() => {
    if (!open) return;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = "auto";
    };
  }, [open]);

  if (!open) return null;

  // Tabs configuration for easy maintenance
  const tabs = [
    { id: "workflow", label: "Core Workflow", icon: <Send size={16} /> },
    { id: "review", label: "Review & Quality", icon: <ShieldCheck size={16} /> },
    { id: "admin", label: "Administration", icon: <Users size={16} /> },
  ];
  return (
    <div
      className="fixed inset-0 z-100 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="user-guide-title"
      onClick={onClose}
    >
      <div
        className="flex h-full max-h-[85vh] w-full max-w-5xl flex-col overflow-hidden rounded-2xl border border-slate-800 bg-slate-900 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        
        {/* Header Section */}
        <div className="flex items-center justify-between border-b border-slate-800 bg-slate-900/50 p-6">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-red-500/10 p-2 text-red-500">
              <BookOpen size={24} />
            </div>
            <div>
              <h2 id="user-guide-title" className="text-xl font-bold text-white">Flare Operational Guide</h2>
              <p className="text-sm text-slate-400">Master the emergency dispatch & management workflow.</p>
            </div>
          </div>
          <button
            type="button"
            aria-label="Close user guide"
            onClick={onClose}
            className="rounded-full p-2 text-slate-400 hover:bg-slate-800 hover:text-white transition-colors"
          >
            <X size={20} />
          </button>
        </div>

        {/* Tab Navigation */}
        <div className="flex gap-1 border-b border-slate-800 bg-slate-950 px-6 py-2">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              aria-pressed={activeTab === tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-all ${
                activeTab === tab.id
                  ? "bg-slate-800 text-white shadow-sm"
                  : "text-slate-500 hover:bg-slate-900 hover:text-slate-300"
              }`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>

        {/* Content Area */}
        <div className="flex-1 overflow-y-auto p-6 scrollbar-thin scrollbar-thumb-slate-700">
          
          {/* TAB: CORE WORKFLOW */}
          {activeTab === "workflow" && (
            <div className="grid gap-6">
              <div className="grid gap-6 md:grid-cols-2">
                <GuideSection 
                  title="1. Creating the Alert" 
                  icon={<Send className="text-blue-400" size={18} />}
                  items={[
                    "Select incident type (Fire, Intruder, Medical, etc.).",
                    "Input the What, Where, and Who details clearly.",
                    "Click 'Draft Message' to initialize the AI engine."
                  ]}
                />
                <GuideSection 
                  title="2. Final Message Preview" 
                  variant="warning"
                  icon={<Eye className="text-amber-400" size={18} />}
                  items={[
                    "A read-only final checkpoint of all channels.",
                    "The exact output recipients will see.",
                    "No changes can be made here; go back to 'Review' if errors exist."
                  ]}
                />
              </div>

              <div className="rounded-xl border border-red-900/30 bg-red-950/10 p-5">
                <div className="flex items-center gap-2 text-red-400 font-semibold mb-3">
                  <Activity size={18} />
                  <h3>3. The Dispatch Process</h3>
                </div>
                <div className="grid gap-4 sm:grid-cols-2 text-sm text-slate-300">
                  <div className="space-y-2">
                    <p className="font-medium text-white">Verification</p>
                    <p>Toggle delivery platforms and recipient scopes. Use <span className="text-blue-400 font-mono">Dry Run</span> to test system health without notifying users.</p>
                  </div>
                  <div className="space-y-2">
                    <p className="font-medium text-white">Confirmation</p>
                    <p>High-severity alerts require a <span className="text-red-400 font-mono">5s countdown</span> and a manual SEND confirmation to prevent accidental triggers.</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB: REVIEW & QUALITY */}
          {activeTab === "review" && (
            <div className="space-y-6">
              <GuideSection 
                title="Translation & Localization" 
                icon={<Languages className="text-emerald-400" size={18} />}
                items={[
                  "AI-generated drafts can be manually edited for tone and local context.",
                  "Pay attention to 'Translation Confidence' metrics.",
                  "Regenerate specific segments if the AI output contains linguistic drift."
                ]}
              />
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
                  <h4 className="text-white font-medium mb-2">Confidence Scores</h4>
                  <p className="text-sm text-slate-400 leading-relaxed">
                    Scores below <span className="text-red-400">0.70</span> indicate potential semantic issues. Manual proofreading is mandatory for these segments.
                  </p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
                  <h4 className="text-white font-medium mb-2">System Monitoring</h4>
                  <p className="text-sm text-slate-400 leading-relaxed">
                    Post-dispatch, monitor the <span className="text-blue-400">Success Rate</span> and <span className="text-blue-400">Latency</span> metrics to ensure delivery integrity.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* TAB: ADMIN */}
          {activeTab === "admin" && (
            <div className="space-y-6">
              <GuideSection 
                title="Recipient Management" 
                icon={<Users className="text-purple-400" size={18} />}
                items={[
                  "Batch import/export contacts using CSV/JSON formats.",
                  "Keep recipient departments accurate so alerts can target the correct group.",
                  "Use Audit Logs to track who modified contact information and when."
                ]}
              />
              <div className="rounded-xl border border-blue-900/30 bg-blue-950/10 p-4 flex gap-4 items-start text-blue-200">
                <ShieldCheck className="shrink-0 mt-1" size={20} />
                <div className="text-sm">
                  <p className="font-semibold">Data Quality Engine</p>
                  <p className="mt-1 opacity-80">Regularly run the Data Quality tool to identify missing phone numbers or duplicate email addresses before an emergency occurs.</p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer Summary */}
        <div className="border-t border-slate-800 bg-slate-950 p-4">
          <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
            <div className="flex items-center gap-2 text-xs font-medium text-amber-400 bg-amber-400/5 px-3 py-1.5 rounded-full border border-amber-400/20">
              <AlertTriangle size={14} />
              Recommended Flow: Draft → Translate → Preview → Dispatch
            </div>
            <button
              type="button"
              onClick={onClose}
              className="w-full rounded-xl bg-slate-800 px-6 py-2 text-sm font-semibold text-white hover:bg-slate-700 transition-all sm:w-auto"
            >
              Got it
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * Reusable Section Component for consistent styling
 */
function GuideSection({ title, items, icon, variant = "default" }) {
  const bgStyles = variant === "warning" ? "bg-amber-950/10 border-amber-900/30" : "bg-slate-950 border-slate-800";
  const titleStyles = variant === "warning" ? "text-amber-200" : "text-white";

  return (
    <section className={`rounded-xl border p-5 ${bgStyles}`}>
      <div className="flex items-center gap-2 mb-3">
        {icon}
        <h3 className={`font-semibold ${titleStyles}`}>{title}</h3>
      </div>
      <ul className="space-y-2 text-sm text-slate-400">
        {items.map((item, idx) => (
          <li key={idx} className="flex gap-2">
            <span className="text-slate-600">•</span>
            {item}
          </li>
        ))}
      </ul>
    </section>
  );
}
