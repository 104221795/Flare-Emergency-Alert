const SENT_MESSAGE_TYPES = ["email_sent", "sms_sent", "telegram_sent"];

/**
 * Format a stored workflow timestamp for the history UI.
 */
export function formatHistoryDate(value) {
  if (!value) return "";

  return new Date(value).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/**
 * Return the short ID shown in History and Monitor-facing UI.
 */
export function getWorkflowDisplayId(workflow) {
  const id =
    workflow?.correlation_id ||
    workflow?.conversation_id ||
    "";

  return String(id).slice(0, 8);
}

/**
 * Return the display title for a persisted alert workflow.
 */
export function getWorkflowTitle(workflow) {
  return workflow?.title || `Incident ${getWorkflowDisplayId(workflow)}`;
}

/**
 * Return a numeric timestamp used for history sorting.
 */
export function getWorkflowSortTime(workflow) {
  const value =
    workflow?.updated_at ||
    workflow?.created_at ||
    0;

  const timestamp =
    typeof value === "number"
      ? value
      : Date.parse(value);

  return Number.isNaN(timestamp) ? 0 : timestamp;
}

/**
 * Build the dispatch-preview shape from stored workflow history data.
 */
export function buildWorkflowPreview(workflow) {
  const messages = workflow?.messages || [];

  const draftMessage =
    messages.find((message) => message.type === "draft") ||
    messages.find((message) => SENT_MESSAGE_TYPES.includes(message.type)) ||
    {};

  const translations = {};

  messages
    .filter((message) => message.type === "translation" && message.language)
    .forEach((message) => {
      translations[message.language] = {
        subject: message.subject || "",
        body: message.body || "",
      };
    });

  const sentPlatforms = [];

  messages.forEach((message) => {
    if (message.type === "email_sent") sentPlatforms.push("email");
    if (message.type === "sms_sent") sentPlatforms.push("sms");
    if (message.type === "telegram_sent") sentPlatforms.push("telegram");
  });

  const plannedPlatforms = sentPlatforms.length
    ? [...new Set(sentPlatforms)]
    : ["email"];

  return {
    subject: draftMessage.subject || workflow?.title || "Generated Message",
    body: draftMessage.body || "",
    severity: draftMessage.severity || "Medium",
    translations,
    planned_platforms: plannedPlatforms,
    fallback_platforms: [],
  };
}