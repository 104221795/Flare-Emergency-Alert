/**
 * Return unique dispatch platforms from a workflow's planned and fallback channels.
 */
export function getAvailableDispatchPlatforms(workflow) {
  return [
    ...new Set([
      ...(workflow?.planned_platforms || []),
      ...(workflow?.fallback_platforms || []),
    ]),
  ];
}

/**
 * Resolve the operator's selected send mode into concrete platform names.
 */
export function resolveSelectedDispatchPlatforms(sendMode, availablePlatforms) {
  if (Array.isArray(sendMode)) {
    return sendMode.filter((platform) =>
      availablePlatforms.includes(platform)
    );
  }

  if (sendMode === "all") {
    return availablePlatforms;
  }

  return [sendMode].filter((platform) =>
    availablePlatforms.includes(platform)
  );
}