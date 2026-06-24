import {
  clearCurrentUser,
  getAccessToken,
  getRefreshToken,
  updateCurrentUser,
} from "@/lib/auth";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "";

const PUBLIC_AUTH_PATHS = new Set([
  "/auth/login",
  "/auth/signup",
  "/auth/google",
  "/auth/password-reset/request",
  "/auth/password-reset/confirm",
]);

function isPublicAuthPath(path) {
  return PUBLIC_AUTH_PATHS.has(path);
}

function getAuthHeader() {
  const token = getAccessToken();

  return token
    ? { Authorization: `Bearer ${token}` }
    : {};
}

function assertApiUrl() {
  if (!API_URL) {
    throw new Error("NEXT_PUBLIC_API_URL is not configured");
  }
}

async function refreshAccessToken() {
  const refreshToken = getRefreshToken();

  if (!refreshToken) {
    return null;
  }

  const response = await fetch(`${API_URL}/auth/refresh`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      refresh_token: refreshToken,
    }),
  });

  if (!response.ok) {
    return null;
  }

  const data = await response.json();

  if (!data?.access_token) {
    return null;
  }

  updateCurrentUser({
    access_token: data.access_token,
    token_type: data.token_type || "bearer",
  });

  return data.access_token;
}

async function request(path, options = {}) {
  assertApiUrl();

  const { _retry, ...fetchOptions } = options;

  const response = await fetch(`${API_URL}${path}`, {
    ...fetchOptions,
    headers: {
      "Content-Type": "application/json",
      ...getAuthHeader(),
      ...(fetchOptions.headers || {}),
    },
  });

  const text = await response.text();

  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    const rawDetail =
      data?.detail ||
      data?.message ||
      text ||
      `Request failed: ${response.status}`;

    const detail = formatApiErrorDetail(rawDetail);

    if (response.status === 401 && isPublicAuthPath(path)) {
      throw new Error(detail);
    }

    if (response.status === 401 && !_retry) {
      const refreshedToken = await refreshAccessToken();

      if (refreshedToken) {
        return request(path, {
          ...options,
          _retry: true,
        });
      }

      clearCurrentUser();

      if (typeof window !== "undefined") {
        window.location.replace("/");
      }

      throw new Error("Session expired. Please log in again.");
    }

    if (response.status === 401) {
      clearCurrentUser();

      if (typeof window !== "undefined") {
        window.location.replace("/");
      }

      throw new Error("Session expired. Please log in again.");
    }

    throw new Error(detail);
  }

  return data;
}

async function requestFormData(path, formData, options = {}) {
  assertApiUrl();

  const { _retry, ...fetchOptions } = options;

  const response = await fetch(`${API_URL}${path}`, {
    ...fetchOptions,
    method: fetchOptions.method || "POST",
    headers: {
      ...getAuthHeader(),
      ...(fetchOptions.headers || {}),
    },
    body: formData,
  });

  const text = await response.text();

  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    const rawDetail =
      data?.detail ||
      data?.message ||
      text ||
      `Request failed: ${response.status}`;

    const detail = formatApiErrorDetail(rawDetail);

    if (response.status === 401 && !_retry) {
      const refreshedToken = await refreshAccessToken();

      if (refreshedToken) {
        return requestFormData(path, formData, {
          ...options,
          _retry: true,
        });
      }

      clearCurrentUser();

      if (typeof window !== "undefined") {
        window.location.replace("/");
      }

      throw new Error("Session expired. Please log in again.");
    }

    if (response.status === 401) {
      clearCurrentUser();

      if (typeof window !== "undefined") {
        window.location.replace("/");
      }

      throw new Error("Session expired. Please log in again.");
    }

    throw new Error(detail);
  }

  return data;
}

function formatApiErrorDetail(rawDetail) {
  if (typeof rawDetail === "string") {
    return rawDetail;
  }

  if (Array.isArray(rawDetail)) {
    return formatValidationErrorArray(rawDetail);
  }

  if (rawDetail && typeof rawDetail === "object") {
    if (rawDetail.message) {
      let message = rawDetail.message;

      if (rawDetail.code) {
        message = `${rawDetail.code}: ${message}`;
      }

      if (rawDetail.existing_recipient) {
        const existing = rawDetail.existing_recipient;
        const contact = [existing.email, existing.phone_number]
          .filter(Boolean)
          .join(" / ");

        message += ` Existing recipient: ${existing.name}${contact ? ` (${contact})` : ""}.`;
      }

      return message;
    }

    if (rawDetail.errors && Array.isArray(rawDetail.errors)) {
      return formatValidationErrorArray(rawDetail.errors);
    }

    return JSON.stringify(rawDetail);
  }

  return String(rawDetail);
}

function formatValidationErrorArray(errors) {
  const messages = errors.map((error) => {
    if (typeof error === "string") {
      return error;
    }

    if (error?.msg) {
      const loc = Array.isArray(error.loc) ? error.loc : [error.loc];
      const fieldPath = loc
        .filter((part) => part !== "body")
        .join(".");
      const reason = error.ctx?.reason ? ` ${error.ctx.reason}` : "";
      return `${fieldPath || "input"}: ${error.msg}${reason}`;
    }

    return JSON.stringify(error);
  });

  return messages.join(" | ");
}


export const api = {
  transcribeVoice(audioBlob) {
    const formData = new FormData();

    const audioType = audioBlob?.type || "";
    const extension = audioType.includes("mp4") ? "m4a" : "webm";

    formData.append("audio", audioBlob, `voice.${extension}`);

    return requestFormData("/api/voice/transcribe", formData, {
      method: "POST",
    });
  },
  
  signup(payload) {
    return request("/auth/signup", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  login(payload) {
    return request("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  requestPasswordReset(payload) {
    return request("/auth/password-reset/request", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  confirmPasswordReset(payload) {
    return request("/auth/password-reset/confirm", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  logout() {
    return request("/auth/logout", {
      method: "POST",
    });
  },

  getConversations() {
    return request("/api/conversations");
  },

  getConversation(conversationId) {
    return request(`/api/conversation/${conversationId}`);
  },

  getMonitorSummary() {
    return request("/api/monitor/summary");
  },

  runDraftWorkflow(payload) {
    return request(
      "/api/orchestrate/draft",
      {
        method: "POST",
        body: JSON.stringify(
          payload
        ),
      }
    );
  },

  runTranslationWorkflow(payload) {
    return request("/api/orchestrate/translate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  regenerateTranslation(payload) {
    return request("/api/orchestrate/translate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  approveWorkflow(payload) {
    return request("/api/orchestrate/approve", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  dispatchWorkflow(payload) {
    return request("/api/orchestrate/send", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  pinConversation(id) {
    return request(`/api/history/conversation/${id}/pin`, { method: "POST" });
  },

  unpinConversation(id) {
    return request(`/api/history/conversation/${id}/unpin`, { method: "POST" });
  },

  highlightConversation(id) {
    return request(`/api/history/conversation/${id}/highlight`, { method: "POST" });
  },

  unhighlightConversation(id) {
    return request(`/api/history/conversation/${id}/unhighlight`, { method: "POST" });
  },

  deleteConversation(id) {
    return request(`/api/history/conversation/${id}/delete`, { method: "POST" });
  },

  restoreConversation(id) {
    return request(`/api/history/conversation/${id}/restore`, { method: "POST" });
  },

  planConversation(id, plannedFor) {
    return request(`/api/history/conversation/${id}/plan`, {
      method: "POST",
      body: JSON.stringify({ planned_for: plannedFor }),
    });
  },

  renameConversation(id, title) {
    return request(`/api/history/conversation/${id}/rename`, {
      method: "POST",
      body: JSON.stringify({ title }),
    });
  },

  getRecipients: () =>
    request("/api/recipients"),

  createRecipient: (payload) =>
    request("/api/recipients", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateRecipient: (id, payload) =>
    request(`/api/recipients/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  toggleRecipient: (id) =>
    request(`/api/recipients/${id}/toggle`, {
      method: "POST",
    }),

  cleanupDuplicateRecipients: () =>
    request("/api/recipients/cleanup-duplicates", {
      method: "POST",
    }),

  importRecipientsCsv: (csv_text) =>
    request("/api/recipients/import-csv", {
      method: "POST",
      body: JSON.stringify({
        csv_text,
      }),
    }),

  sendTestEmail: (payload) =>
    request("/api/test/email", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  sendTestSMS: (payload) =>
    request("/api/test/sms", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  
  getTestSMSStatus: (correlationId) =>
    request(`/api/test/sms/status/${correlationId}`),

  sendTestTelegram: (payload) =>
    request("/api/test/telegram", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getResumableWorkflows() {
    return request(
      "/api/history/resumable"
    );
  },

  getAvailablePlatforms() {
    return request(
      "/api/platforms/available"
    );
  },

  getAuditLogs() {
    return request("/api/audit/logs");
  },

  googleLogin(payload) {
    return request("/auth/google", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getAdmins() {
    return request("/api/admins");
  },

  updateAdminRole(adminId, role) {
    return request(`/api/admins/${adminId}/role?role=${role}`, {
      method: "PUT",
    });
  },
};
