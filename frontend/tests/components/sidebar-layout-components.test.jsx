import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Navigation from "@/components/Navigation";
import AppFooter from "@/components/layout/AppFooter";
import AppHeader from "@/components/layout/AppHeader";
import AppShell from "@/components/layout/AppShell";
import UserGuideModal from "@/components/layout/UserGuideModal";
import DeletedTab from "@/components/dashboard/sidebar/DeletedTab";
import DraftsTab from "@/components/dashboard/sidebar/DraftsTab";
import HistoryTab from "@/components/dashboard/sidebar/HistoryTab";
import IncidentCard from "@/components/dashboard/sidebar/IncidentCard";
import SidebarPagination from "@/components/dashboard/sidebar/SidebarPagination";
import SidebarTabs from "@/components/dashboard/sidebar/SidebarTabs";
import Sidebar from "@/components/dashboard/sidebar/Sidebar";
import { setCurrentUser } from "@/lib/auth";
import { api } from "@/lib/api";

vi.mock("@/lib/api", () => ({ api: { logout: vi.fn() } }));

const conversations = [
  { conversation_id: "conv-1", title: "Fire Drill", updated_at: "2026-01-02", is_deleted: false, is_pinned: true },
  { conversation_id: "conv-2", title: "Weather Alert", updated_at: "2026-01-01", is_deleted: false, is_highlighted: true },
  { conversation_id: "conv-3", title: "Deleted Alert", updated_at: "2026-01-03", is_deleted: true, status: "deleted" },
];

describe("navigation and layout components", () => {
  it("Navigation highlights current path and renders vertical variant", () => {
    globalThis.__TEST_PATHNAME__ = "/monitor";

    localStorage.setItem(
      "currentUser",
      JSON.stringify({
        id: 1,
        username: "admin",
        email: "admin@example.com",
        role: "super_admin",
        access_token: "test-token",
        refresh_token: "test-refresh-token",
      })
    );

    localStorage.setItem(
      "currentUser",
      JSON.stringify({
        id: 1,
        username: "admin",
        email: "admin@example.com",
        role: "super_admin",
        access_token: "test-token",
        refresh_token: "test-refresh-token",
      })
    );

    render(<Navigation variant="vertical" />);
    expect(screen.getByText("Send Alert")).toBeInTheDocument();
    expect(screen.getByText("Monitor").closest("a")).toHaveAttribute("href", "/monitor");
    expect(screen.getByText("Admin")).toBeInTheDocument();

    localStorage.removeItem("currentUser");
  });

  it("AppFooter and AppShell render shared layout", () => {
    render(<AppShell showHeader={false}><div>Child content</div></AppShell>);
    expect(screen.getByText("Child content")).toBeInTheDocument();
    expect(screen.getByText(/© 2026 Flare/)).toBeInTheDocument();
    render(<AppFooter />);
    expect(screen.getAllByText(/Emergency Communication System/).length).toBeGreaterThan(0);
  });

  it("AppHeader opens guide/menu and logs out", async () => {
    const user = userEvent.setup();
    setCurrentUser({ username: "solar", role: "operator" }, true);
    api.logout.mockResolvedValue({ ok: true });
    render(<AppHeader onOpenSidebar={vi.fn()} />);
    expect(screen.getByText("Flare")).toBeInTheDocument();
    await user.click(await screen.findByRole("button", { name: /user guide/i }));
    expect(screen.getByText(/Flare Operational Guide/i)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /got it/i }));
    await user.click(await screen.findByRole("button", { name: /logout/i }));
    expect(screen.getByText(/are you sure/i)).toBeInTheDocument();
  });

  it("UserGuideModal supports tabs, escape, and close", async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    render(<UserGuideModal open onClose={onClose} />);
    expect(screen.getByText(/Core Workflow/i)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Review & Quality/i }));
    expect(screen.getByText(/Translation & Localization/i)).toBeInTheDocument();
    await user.keyboard("{Escape}");
    expect(onClose).toHaveBeenCalled();
  });
});

describe("sidebar components", () => {
  it("IncidentCard and pagination render actions", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();
    const setPage = vi.fn();
    render(<><IncidentCard title="Incident" subtitle="Sub" meta="Meta" onClick={onClick} actions={<button>Action</button>} badges={[{ label: "Pinned", className: "" }]} /><SidebarPagination page={1} totalPages={2} setPage={setPage} /></>);
    await user.click(screen.getByText("Incident"));
    expect(onClick).toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: /next/i }));
    expect(setPage).toHaveBeenCalledWith(expect.any(Function));
    expect(setPage.mock.calls[0][0](1)).toBe(2);
  });

  it("SidebarTabs switches filters and deleted state", async () => {
    const user = userEvent.setup();
    const setHistoryFilter = vi.fn();
    const setShowDeleted = vi.fn();
    const setActiveTab = vi.fn();
    render(<SidebarTabs activeTab="history" setActiveTab={setActiveTab} />);
    await user.click(screen.getByRole("button", { name: /unsent drafts/i }));
    expect(setActiveTab).toHaveBeenCalledWith("queue");
    await user.click(screen.getByRole("button", { name: /deleted/i }));
    expect(setActiveTab).toHaveBeenCalledWith("deleted");
  });

  it("HistoryTab filters and triggers conversation/history actions", async () => {
    const user = userEvent.setup();
    const loadConversation = vi.fn();
    const historyAction = vi.fn();
    render(<HistoryTab historyLoading={false} historySearch="" setHistorySearch={vi.fn()} historyFilter="all" setHistoryFilter={vi.fn()} historySort="recent" setHistorySort={vi.fn()} filteredConversations={conversations.filter((c) => !c.is_deleted)} loadConversations={vi.fn()} loadConversation={loadConversation} historyAction={historyAction} />);
    expect(screen.getByText("Fire Drill")).toBeInTheDocument();
    await user.click(screen.getByText("Fire Drill"));
    expect(loadConversation).toHaveBeenCalledWith("conv-1");
  });

  it("DraftsTab resumes and dismisses draft workflows", async () => {
    const user = userEvent.setup();
    const loadConversation = vi.fn();
    const setResumeQueue = vi.fn((updater) => updater([{ conversation_id: "d1" }]));
    render(<DraftsTab resumeQueue={[{ conversation_id: "d1", title: "Draft A", stage: "draft_ready", updated_at: "2026-01-01" }]} setResumeQueue={setResumeQueue} loadResumeQueue={vi.fn()} loadConversation={loadConversation} />);
    await user.click(screen.getByRole("button", { name: /resume/i }));
    expect(loadConversation).toHaveBeenCalledWith("d1");
    await user.click(screen.getByRole("button", { name: /dismiss/i }));
    expect(setResumeQueue).toHaveBeenCalled();
  });

  it("DeletedTab restores deleted conversations", async () => {
    const user = userEvent.setup();
    const historyAction = vi.fn();
    render(<DeletedTab historySearch="" setHistorySearch={vi.fn()} historySort="recent" setHistorySort={vi.fn()} conversations={conversations} loadConversations={vi.fn()} historyAction={historyAction} />);
    expect(screen.getByText("Deleted Alert")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /restore/i }));
    expect(historyAction).toHaveBeenCalledWith("restore", conversations[2]);
  });

  it("Sidebar composes history, drafts and deleted tabs", () => {
    render(<Sidebar historyLoading={false} historySearch="" setHistorySearch={vi.fn()} historyFilter="all" setHistoryFilter={vi.fn()} historySort="recent" setHistorySort={vi.fn()} showDeleted={false} setShowDeleted={vi.fn()} filteredConversations={conversations.filter((c) => !c.is_deleted)} conversations={conversations} loadConversations={vi.fn()} loadConversation={vi.fn()} historyAction={vi.fn()} resumeQueue={[]} setResumeQueue={vi.fn()} loadResumeQueue={vi.fn()} />);
    expect(screen.getByRole("button", { name: "History" })).toBeInTheDocument();
    expect(screen.getByText("Fire Drill")).toBeInTheDocument();
  });
});
