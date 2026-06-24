export const LANGUAGE_OPTIONS = [
  { label: "Vietnamese", value: "vi" },
  { label: "Chinese", value: "cn" },
  { label: "Korean", value: "ko" },
];

export const LANG_LABELS = {
  vi: "Vietnamese",
  cn: "Chinese",
  ko: "Korean",
};

export const DEMO_SCENARIOS = [
  {
    id: "fire-gym",
    label: "Fire Drill",
    incidentType: "Fire / Smoke Incident",
    details:
      "Smoke has been reported near the gym storage room. Students have been moved to the outdoor assembly area. No injuries are reported. Fire services have been contacted. Parents should avoid the west parking lot until further notice.",
  },
  {
    id: "lockdown-main",
    label: "Lockdown Drill",
    incidentType: "Security Threat / Lockdown",
    details:
      "The main campus is in lockdown due to a reported security concern near the front entrance. Students and staff are secure inside classrooms. Police have been contacted. Parents should not come to campus until an all-clear update is sent.",
  },
  {
    id: "medical-cafeteria",
    label: "Medical Drill",
    incidentType: "Health / Medical Emergency",
    details:
      "A student medical emergency occurred in the cafeteria. The student is receiving care from the school nurse and emergency services are on the way. Nearby students have been moved to another area. A follow-up update will be sent in 20 minutes.",
  },
  {
    id: "weather-flooding",
    label: "Severe Weather Drill",
    incidentType: "Severe Weather / Flooding",
    details:
      "Heavy rain has caused localized flooding near the east entrance and lower parking area. Students are safe inside the main building. Bus routes may be delayed by 20 minutes. Parents should use the north entrance for pickup. A weather update will be sent in 30 minutes.",
  },
  {
    id: "transport-delay",
    label: "Transport Delay Drill",
    incidentType: "Transport / Dismissal Delay",
    details:
      "Afternoon dismissal is delayed because several bus routes are affected by road closures near campus. Students are supervised in the gym while buses are rerouted. Expected delay is 25 minutes. Parents using car pickup should follow staff direction at the main gate.",
  },
];

export function emptyWorkflow() {
  return {
    subject: "",
    body: "",
    severity: "Medium",
    translations: {},
    correlation_id: null,
    conversation_id: null,
    planned_platforms: [],
    fallback_platforms: [],
    translation_status: "skipped",
    draft_status: "unknown",
    drafter_attempts: 0,
    needs_draft_review: false,
    needs_translation_review: false,
    monitor: null,
    delivery_attempts: [],
    template_review: null,
    dispatch_estimate: null,
  };
}

export function buildWorkflowAlerts(workflow) {
  const alerts = [];

  if (workflow.draft_status === "fallback") {
    alerts.push({
      type: "warning",
      text: "Fallback draft was used. Please review before sending.",
    });
  }

  if (
    workflow.draft_status === "success" &&
    Number(workflow.drafter_attempts || 0) > 1
  ) {
    alerts.push({
      type: "warning",
      text: "Drafter required retry before successful generation.",
    });
  }

  if (workflow.translation_status === "partial_success") {
    alerts.push({
      type: "warning",
      text: "Some translations completed with warnings.",
    });
  }

  if (workflow.translation_status === "failed") {
    alerts.push({
      type: "warning",
      text: "Translation failed. Review before dispatch.",
    });
  }

  if (
    workflow.draft_status === "success" &&
    workflow.translation_status === "success"
  ) {
    alerts.push({
      type: "success",
      text: "Workflow completed successfully.",
    });
  }

  return alerts;
}
