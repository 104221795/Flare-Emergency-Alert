import { describe, expect, it, vi, beforeEach } from "vitest";

async function loadApi() {
  vi.resetModules();
  process.env.NEXT_PUBLIC_API_URL = "http://backend.test";
  return import("@/lib/api");
}

function mockFetchJson(data = { ok: true }, ok = true, status = 200) {
  global.fetch = vi.fn().mockResolvedValue({
    ok,
    status,
    text: vi.fn().mockResolvedValue(JSON.stringify(data)),
  });
}

describe("api client", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it.each([
    ["signup", ["/auth/signup", { method: "POST" }], [{ username: "admin" }]],
    ["login", ["/auth/login", { method: "POST" }], [{ username: "admin", password: "x" }]],
    ["logout", ["/auth/logout", { method: "POST" }], []],
    ["getConversations", ["/api/conversations", undefined], []],
    ["getConversation", ["/api/conversation/abc", undefined], ["abc"]],
    ["getMonitorSummary", ["/api/monitor/summary", undefined], []],
    ["runDraftWorkflow", ["/api/orchestrate/draft", { method: "POST" }], [{ details: "fire" }]],
    ["runTranslationWorkflow", ["/api/orchestrate/translate", { method: "POST" }], [{ languages: ["vi"] }]],
    ["regenerateTranslation", ["/api/orchestrate/translate", { method: "POST" }], [{ languages: ["vi"] }]],
    ["approveWorkflow", ["/api/orchestrate/approve", { method: "POST" }], [{ conversation_id: "conv-1", correlation_id: "corr-1" }]],
    ["dispatchWorkflow", ["/api/orchestrate/send", { method: "POST" }], [{ send_mode: "all" }]],
    ["getRecipients", ["/api/recipients", undefined], []],
    ["getAvailablePlatforms", ["/api/platforms/available", undefined], []],
    ["getAuditLogs", ["/api/audit/logs", undefined], []],
    ["sendTestEmail", ["/api/test/email", { method: "POST" }], [{ subject: "Test" }]],
    ["sendTestTelegram", ["/api/test/telegram", { method: "POST" }], [{ subject: "Test" }]],
  ])("%s calls the expected backend route", async (method, [path, options], args) => {
    mockFetchJson({ ok: true });
    const { api } = await loadApi();

    await api[method](...args);

    expect(fetch).toHaveBeenCalledTimes(1);
    const [url, init] = fetch.mock.calls[0];
    expect(url).toBe(`http://backend.test${path}`);
    if (options?.method) expect(init.method).toBe(options.method);
    expect(init.headers["Content-Type"]).toBe("application/json");
  });

  it.each([
    ["pinConversation", "/api/history/conversation/abc/pin"],
    ["unpinConversation", "/api/history/conversation/abc/unpin"],
    ["highlightConversation", "/api/history/conversation/abc/highlight"],
    ["unhighlightConversation", "/api/history/conversation/abc/unhighlight"],
    ["deleteConversation", "/api/history/conversation/abc/delete"],
    ["restoreConversation", "/api/history/conversation/abc/restore"],
  ])("%s calls history action route", async (method, path) => {
    mockFetchJson({ ok: true });
    const { api } = await loadApi();
    await api[method]("abc");
    expect(fetch.mock.calls[0][0]).toBe(`http://backend.test${path}`);
    expect(fetch.mock.calls[0][1].method).toBe("POST");
  });

  it("throws readable backend errors", async () => {
    mockFetchJson({ detail: { message: "Bad request" } }, false, 400);
    const { api } = await loadApi();
    await expect(api.getRecipients()).rejects.toThrow("Bad request");
  });

  it("sends JSON request bodies", async () => {
    mockFetchJson({ ok: true });
    const { api } = await loadApi();
    await api.createRecipient({ name: "Parent", email: "p@example.com" });
    expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
      name: "Parent",
      email: "p@example.com",
    });
  });
});
