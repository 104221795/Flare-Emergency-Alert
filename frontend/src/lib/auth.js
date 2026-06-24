const SESSION_KEY = "currentUser";

export function getCurrentUser() {
  if (typeof window === "undefined")
    return null;

  const raw =
    localStorage.getItem(
      SESSION_KEY
    ) ||
    sessionStorage.getItem(
      SESSION_KEY
    );

  if (!raw) return null;

  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function setCurrentUser(
  user,
  remember = true
) {
  localStorage.removeItem(SESSION_KEY);
  sessionStorage.removeItem(SESSION_KEY);

  const storage = remember
    ? localStorage
    : sessionStorage;

  storage.setItem(
    SESSION_KEY,
    JSON.stringify(user)
  );
}

export function clearCurrentUser() {
  localStorage.removeItem(
    SESSION_KEY
  );
  sessionStorage.removeItem(
    SESSION_KEY
  );
}

export function getUserRole(user = getCurrentUser()) {
  return user?.role || "viewer";
}

export function isViewer(user = getCurrentUser()) {
  return getUserRole(user) === "viewer";
}

export function isOperatorOrAdmin(user = getCurrentUser()) {
  const role = getUserRole(user);
  return role === "operator" || role === "super_admin";
}

export function isSuperAdmin(user = getCurrentUser()) {
  return getUserRole(user) === "super_admin";
}

export function getAccessToken() {
  const user = getCurrentUser();
  return user?.access_token || "";
}

export function getRefreshToken() {
  const user = getCurrentUser();
  return user?.refresh_token || "";
}

export function updateCurrentUser(patch) {
  if (typeof window === "undefined") return null;

  const current = getCurrentUser();
  if (!current) return null;

  const updated = {
    ...current,
    ...patch,
  };

  const storage = localStorage.getItem(SESSION_KEY)
    ? localStorage
    : sessionStorage;

  storage.setItem(
    SESSION_KEY,
    JSON.stringify(updated)
  );

  return updated;
}

export function normalizeAuthResponse(response) {
  const baseUser = response?.user || response;

  if (!baseUser || typeof baseUser !== "object") {
    return null;
  }

  return {
    ...baseUser,
    access_token:
      response?.access_token ||
      baseUser.access_token ||
      "",
    refresh_token:
      response?.refresh_token ||
      baseUser.refresh_token ||
      "",
    token_type:
      response?.token_type ||
      baseUser.token_type ||
      "bearer",
  };
}