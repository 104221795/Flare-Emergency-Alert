import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LoginPage from "@/app/login/page";
import SignupPage from "@/app/signup/page";
import MonitorPage from "@/app/monitor/page";
import AdminPage from "@/app/admin/page";
import DashboardPage from "@/app/dashboard/page";
import RootLayout from "@/app/layout";
import GoogleProvider from "@/components/auth/GoogleProvider";
import { api } from "@/lib/api";
import * as auth from "@/lib/auth";

vi.mock("@/lib/api", () => ({
  api: {
    login: vi.fn(),
    signup: vi.fn(),
    logout: vi.fn(),
    getMonitorSummary: vi.fn(),
    getRecipients: vi.fn(),
    getAuditLogs: vi.fn(),
    getConversations: vi.fn(),
    getResumableWorkflows: vi.fn(),
  },
}));

describe("Next app pages", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.spyOn(auth, "getCurrentUser").mockReturnValue({
      id: 1,
      username: "admin",
      email: "admin@example.com",
      role: "super_admin",
      access_token: "test-token",
      refresh_token: "test-refresh-token",
    });
    vi.spyOn(auth, "setCurrentUser").mockImplementation(() => {});
    vi.spyOn(auth, "clearCurrentUser").mockImplementation(() => {});
    Object.defineProperty(window, "location", {
      value: { href: "" },
      writable: true,
    });
  });

  it("RootLayout renders children", () => {
    const layout = RootLayout({
      children: <div>Root child</div>,
    });

    expect(layout.props.lang).toBe("en");

    expect(
      layout.props.children.props.children.props.children.props.children
    ).toBe("Root child");
  });

  it("LoginPage validates required fields and logs in", async () => {
    const user = userEvent.setup();
    api.login.mockResolvedValue({ username: "admin" });
    render(
      <GoogleProvider>
        <LoginPage />
      </GoogleProvider>
    );
    await user.click(screen.getByRole("button", { name: /^login$/i }));
    expect(screen.getByText("Username is required")).toBeInTheDocument();

    await user.type(screen.getByLabelText ? screen.getByRole("textbox") : screen.getAllByRole("textbox")[0], "admin");
    await user.type(document.querySelector('input[type="password"]'), "StrongPass1!");
    await user.click(screen.getByRole("button", { name: /^login$/i }));
    await waitFor(() => expect(api.login).toHaveBeenCalledWith({ username: "admin", password: "StrongPass1!" }));
  });

  it("SignupPage enables submit only after valid input", async () => {
    const user = userEvent.setup();
    api.signup.mockResolvedValue({ ok: true });
    api.login.mockResolvedValue({ username: "solar" });
    render(<SignupPage />);
    expect(screen.getByText("Create A Flare Account")).toBeInTheDocument();
    const inputs = document.querySelectorAll("input");
    await user.type(inputs[0], "solar");
    await user.type(inputs[1], "solar@example.com");
    await user.type(inputs[2], "StrongPass1!");
    await user.type(inputs[3], "StrongPass1!");
    await user.click(screen.getByRole("button", { name: /sign up/i }));
    await waitFor(() => expect(api.signup).toHaveBeenCalled());
    expect(api.login).toHaveBeenCalledWith({ username: "solar", password: "StrongPass1!" });
  });

  it("MonitorPage loads summary data for logged-in users", async () => {
    api.getMonitorSummary.mockResolvedValue({
      summary: { total_incidents: 2, success_rate: 90 },
      advanced: {},
      incident_rows: [],
      channel_rows: [],
      platform_health_rows: [],
      recent_logs: [],
    });
    render(<MonitorPage />);
    await waitFor(() => expect(api.getMonitorSummary).toHaveBeenCalled());
    expect(screen.getByRole("button", { name: /refresh data/i })).toBeInTheDocument();
  });

  it("AdminPage loads admin tabs and recipient data", async () => {
    render(<AdminPage />);

    await waitFor(() => {
      expect(screen.getByText("Admin Dashboard")).toBeInTheDocument();
    });

    expect(api.getRecipients).toHaveBeenCalled();
    expect(screen.getByRole("button", { name: "Add" })).toBeInTheDocument();
  });

  it("DashboardPage renders null until authenticated state loads", () => {
    vi.spyOn(auth, "getCurrentUser").mockReturnValue(null);
    render(<DashboardPage />);
    expect(screen.queryByText("Create Emergency Alert")).not.toBeInTheDocument();
  });
});
