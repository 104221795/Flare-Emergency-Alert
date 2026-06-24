export function buildDeliveryRows(workflow) {
  const attempts = workflow.delivery_attempts || [];
  const rows = [];

  if (attempts.length > 0) {
    attempts.forEach((attempt, attemptIndex) => {
      if (
        attempt?.results &&
        typeof attempt.results === "object"
      ) {
        Object.entries(attempt.results).forEach(
          ([platform, result]) => {
            rows.push({
              platform,
              result,
              attempt: attemptIndex + 1,
            });
          }
        );
      } else if (attempt?.platform) {
        rows.push({
          platform: attempt.platform,
          result: attempt,
          attempt: attemptIndex + 1,
        });
      } else {
        rows.push({
          platform: `Attempt ${attemptIndex + 1}`,
          result: attempt,
          attempt: attemptIndex + 1,
        });
      }
    });

    return rows;
  }

  const channelResults =
    workflow.last_delivery?.results &&
    typeof workflow.last_delivery.results === "object"
      ? workflow.last_delivery.results
      : {};

  Object.entries(channelResults).forEach(([platform, result]) => {
    rows.push({
      platform,
      result,
      attempt: 1,
    });
  });

  return rows;
}

export function buildPreviewContent(workflow, languageTab) {
  const subject = workflow.subject || "";
  const body = workflow.body || "";
  const translations = workflow.translations || {};

  if (languageTab === "english") {
    return { subject, body };
  }

  if (languageTab === "all") {
    let combinedBody = body;

    Object.entries(translations).forEach(([lang, content]) => {
      if (content?.body) {
        combinedBody += `\n\n--- ${lang.toUpperCase()} ---\n${content.body}`;
      }
    });

    return {
      subject,
      body: combinedBody,
    };
  }

  const selected = translations[languageTab];

  return {
    subject: selected?.subject || subject,
    body: selected?.body || body,
  };
}

export function getPlatformInfo(workflow) {
  const primaryPlatforms = workflow.planned_platforms || [];
  const fallbackPlatforms = workflow.fallback_platforms || [];

  const platforms = [...primaryPlatforms, ...fallbackPlatforms];

  const hasEmail = platforms.some((p) =>
    String(p).toLowerCase().includes("email")
  );

  const hasSMS = platforms.some((p) =>
    String(p).toLowerCase().includes("sms")
  );

  const hasTelegram = platforms.some((p) =>
    String(p).toLowerCase().includes("telegram")
  );

  const channelTabs = [];

  if (hasEmail) channelTabs.push("email");
  if (hasSMS) channelTabs.push("sms");
  if (hasTelegram) channelTabs.push("telegram");

  return {
    primaryPlatforms,
    fallbackPlatforms,
    platforms,
    hasEmail,
    hasSMS,
    hasTelegram,
    channelTabs,
  };
}