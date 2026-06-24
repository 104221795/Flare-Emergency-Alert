

"use client";
import { useRef, useState } from "react";
import { PlayCircle } from "lucide-react";

import VoiceRecorderButton from "./VoiceRecorderButton";
import { DEMO_SCENARIOS } from "@/lib/workflow";

export default function CreateAlertForm({
  incidentType,
  setIncidentType,
  details,
  setDetails,
  loadingAction,
  onSubmit,
}) {
  const voiceBaseDetailsRef = useRef("");
  const [voiceTranscriptReady, setVoiceTranscriptReady] = useState(false);
  const [selectedScenarioLabel, setSelectedScenarioLabel] = useState("");

  const incidentOptions = [
    "Fire / Smoke Incident",
    "Severe Weather / Flooding",
    "Security Threat / Lockdown",
    "Health / Medical Emergency",
    "Transport / Dismissal Delay",
    "General Urgent Notice",
  ];

  function applyScenario(scenario) {
    setIncidentType(scenario.incidentType);
    setDetails(scenario.details);
    setSelectedScenarioLabel(scenario.label);
    setVoiceTranscriptReady(false);
  }

  return (
    <form
      onSubmit={onSubmit}
      className="rounded-2xl border border-slate-800 bg-slate-900 p-5 sm:p-6"
    >
      <div className="flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="text-lg font-semibold">
          Create Emergency Alert
        </h2>
      </div>

      <div className="mt-4 rounded-xl border border-red-900/60 bg-red-950/20 p-3">
        <div className="flex items-center gap-2">
          <PlayCircle className="h-4 w-4 text-red-300" aria-hidden="true" />
          <p className="text-sm font-semibold text-red-100">
            Simulation Mode
          </p>
        </div>

        <p className="mt-2 text-sm leading-6 text-red-100/80">
          Load a sample incident for demos or drills. This only fills the
          Details field; nothing is sent until you review and confirm dispatch.
        </p>

        <div className="mt-3 flex flex-wrap gap-2">
          {DEMO_SCENARIOS.map((scenario) => (
            <button
              key={scenario.id}
              type="button"
              onClick={() => applyScenario(scenario)}
              disabled={loadingAction !== null}
              className={`rounded-xl border px-3 py-2 text-sm font-medium transition disabled:opacity-60 ${
                selectedScenarioLabel === scenario.label
                  ? "border-red-400 bg-red-600 text-white"
                  : "border-red-900/70 bg-slate-950 text-red-100 hover:bg-red-950"
              }`}
            >
              {scenario.label}
            </button>
          ))}
        </div>

        {selectedScenarioLabel && (
          <p className="mt-3 rounded-lg border border-red-900/60 bg-slate-950 px-3 py-2 text-sm text-red-100">
            Loaded: {selectedScenarioLabel}. Review the details, then draft the
            message.
          </p>
        )}
      </div>

      <div className="mt-4">
        <label
          htmlFor="incident-type"
          className="mb-2 block text-sm font-medium text-slate-300"
        >
          Incident Type
        </label>

        <select
          id="incident-type"
          value={incidentType}
          onChange={(e) =>
            setIncidentType(e.target.value)
          }
          className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm outline-none focus:border-red-500"
        >
          {incidentOptions.map((item) => (
            <option
              key={item}
              value={item}
            >
              {item}
            </option>
          ))}
        </select>

        <div className="mt-3 rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-sm text-slate-300">
          <p className="font-medium text-slate-100">
            Suggested details
          </p>

          {incidentType ===
          "Fire / Smoke Incident" && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-400">
              <li>Which building or area?</li>
              <li>Any injuries reported?</li>
              <li>Evacuation status?</li>
              <li>Pickup / dismissal changes?</li>
              <li>Emergency services on site?</li>
            </ul>
          )}

          {incidentType ===
          "Severe Weather / Flooding" && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-400">
              <li>Weather condition?</li>
              <li>School closure status?</li>
              <li>Transport affected?</li>
              <li>Pickup timing changes?</li>
            </ul>
          )}

          {incidentType ===
          "Security Threat / Lockdown" && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-400">
              <li>Threat location?</li>
              <li>Campus secured?</li>
              <li>Police contacted?</li>
              <li>Pickup delays?</li>
            </ul>
          )}

          {incidentType ===
          "Health / Medical Emergency" && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-400">
              <li>How many affected?</li>
              <li>Medical response on site?</li>
              <li>Isolation / closure needed?</li>
              <li>Next health update timing?</li>
            </ul>
          )}

          {incidentType ===
          "Transport / Dismissal Delay" && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-400">
              <li>Which routes affected?</li>
              <li>Expected delay time?</li>
              <li>Alternative pickup plan?</li>
            </ul>
          )}

          {incidentType ===
          "General Urgent Notice" && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-400">
              <li>What happened?</li>
              <li>Who is affected?</li>
              <li>What should parents do?</li>
              <li>When is next update?</li>
            </ul>
          )}
        </div>
      </div>

      <label
        htmlFor="incident-details"
        className="mt-4 mb-2 block text-sm font-medium text-slate-300"
      >
        Details
      </label>

      <textarea
        id="incident-details"
        className="mt-4 min-h-40 sm:min-h-48 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-red-500"
        placeholder="Describe what happened, location, current actions, injuries, dismissal changes..."
        value={details}
        onChange={(e) => {
          setDetails(e.target.value);
          setSelectedScenarioLabel("");
          setVoiceTranscriptReady(false);
        }}
      />
      <VoiceRecorderButton
        disabled={loadingAction !== null}
        onRecordingStart={() => {
          voiceBaseDetailsRef.current = details;
          setVoiceTranscriptReady(false);
        }}
        onInterimTranscript={(transcript) => {
          const cleanTranscript = transcript.trim();
          const base = voiceBaseDetailsRef.current?.trim();

          setDetails(base ? `${base}\n${cleanTranscript}` : cleanTranscript);
          setSelectedScenarioLabel("");
          setVoiceTranscriptReady(false);
        }}
        onTranscript={(transcript) => {
          const base = voiceBaseDetailsRef.current?.trim();
          setDetails(base ? `${base}\n${transcript}` : transcript);
          setSelectedScenarioLabel("");
          setVoiceTranscriptReady(true);
        }}
      />
      {voiceTranscriptReady && (
        <div className="mt-3 flex flex-col gap-3 rounded-xl border border-emerald-900 bg-emerald-950/30 p-3 text-sm text-emerald-100 sm:flex-row sm:items-center sm:justify-between">
          <p>
            Voice transcription completed successfully.
          </p>

          {/* <button
            type="button"
            onClick={() => onSubmit()}
            disabled={loadingAction !== null}
            className="rounded-xl bg-emerald-600 px-4 py-2 font-semibold text-white transition hover:bg-emerald-500 disabled:opacity-60"
          >
            Draft now
          </button> */}
        </div>
      )}

      <button
        type="submit"
        disabled={loadingAction !== null}
        className="mt-5 w-full rounded-xl bg-red-600 px-5 py-3 font-semibold transition hover:bg-red-500 disabled:opacity-60 sm:w-auto"
      >
        <span className="flex items-center justify-center gap-2">
          {loadingAction === "draft" && (
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
          )}
          {loadingAction === "draft" ? "Drafting..." : "Draft Message"}
        </span>
      </button>
    </form>
  );
}
