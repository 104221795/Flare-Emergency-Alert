export function formatValue(value, suffix = "") {
  if (value === null || value === undefined || value === "") return "-";

  const num = Number(value);

  if (!Number.isFinite(num)) return "-";

  return `${num.toFixed(2)}${suffix}`;
}

export function cx(...classes) {
  return classes.filter(Boolean).join(" ");
}

export function getRateTone(value) {
  const rate = Number(value || 0);

  if (rate >= 90) return "emerald";
  if (rate >= 70) return "amber";
  return "red";
}

export function getStatusClasses(status) {
  const normalized = String(status || "").toLowerCase();

  if (normalized === "success" || normalized === "sent" || normalized === "delivered") {
    return "bg-emerald-950 text-emerald-300 border-emerald-900/70";
  }

  if (normalized === "failed" || normalized === "error") {
    return "bg-red-950 text-red-300 border-red-900/70";
  }

  if (
    normalized === "partial" ||
    normalized === "partial_success" ||
    normalized === "partial_failure"
  ) {
    return "bg-amber-950 text-amber-300 border-amber-900/70";
  }

  return "bg-slate-800 text-slate-300 border-slate-700";
}

export function formatStatusLabel(value) {
  if (!value) return "-";

  const normalized = String(value).toLowerCase();

  const labels = {
    pending: "Pending",
    success: "Success",
    sent: "Sent",
    delivered: "Delivered",
    failed: "Failed",
    error: "Error",
    partial: "Partial",
    partial_success: "Partial Success",
    partial_failure: "Partial Failure",
    fallback: "Fallback",
    skipped: "Skipped",
    unknown: "Unknown",
  };

  if (labels[normalized]) {
    return labels[normalized];
  }

  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

export function formatChannelLabel(value) {
  if (!value) return "Unknown";

  const normalized = String(value).toLowerCase();

  const labels = {
    sms: "SMS",
    email: "Email",
    telegram: "Telegram",
  };

  if (labels[normalized]) {
    return labels[normalized];
  }

  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

export function formatEventLabel(value) {
  if (!value) return "System Event";

  const labels = {
    draft_generated: "Draft Generated",
    draft_started: "Draft Started",
    translation: "Translation Requested",
    translation_completed: "Translation Completed",
    send_attempt: "Send Attempt Started",
    send_status: "Send Status Updated",
    dispatch: "Emergency Dispatch",
    create_recipient: "Recipient Created",
    update_recipient: "Recipient Updated",
    toggle_recipient: "Recipient Status Updated",
    import_recipient: "Recipient Imported",
    admin_role_update: "Admin Role Updated",
    conversation_approved: "Workflow Approved",
  };

  if (labels[value]) {
    return labels[value];
  }

  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}