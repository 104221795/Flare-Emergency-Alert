import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import AdminTabs from "@/components/admin/AdminTabs";
import AuditLogTable from "@/components/admin/AuditLogTable";
import DataQualityTab from "@/components/admin/DataQualityTab";
import ImportExportTab from "@/components/admin/ImportExportTab";
import RecipientForm from "@/components/admin/RecipientForm";
import RecipientTable from "@/components/admin/RecipientTable";
import TestContactTab from "@/components/admin/TestContactTab";
import { api } from "@/lib/api";

vi.mock("@/lib/api", () => ({
  api: {
    importRecipientsCsv: vi.fn(),
    sendTestEmail: vi.fn(),
    sendTestSMS: vi.fn(),
    getTestSMSStatus: vi.fn(),
    sendTestTelegram: vi.fn(),
  },
}));

const recipients = [
  { id: 1, name: "Alice Parent", role: "Parent", department: "Grade 1", email: "alice@example.com", phone_number: "123", priority: 1, notes: "", is_active: true },
  { id: 2, name: "Bob Parent", role: "Parent", department: "Grade 2", email: "", phone_number: "456", priority: 2, notes: "", is_active: false },
  { id: 3, name: "Clone Parent", role: "Parent", department: "Grade 1", email: "alice@example.com", phone_number: "789", priority: 3, notes: "", is_active: true },
];

describe("admin components", () => {
  it("AdminTabs renders all tabs and updates selected tab", async () => {
    const user = userEvent.setup();
    const setTab = vi.fn();
    render(<AdminTabs tab="add" setTab={setTab} />);
    expect(screen.getByRole("button", { name: "Add" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Audit Log" }));
    expect(setTab).toHaveBeenCalledWith("audit");
  });

  it("AuditLogTable renders empty and populated states", () => {
    const { rerender } = render(<AuditLogTable logs={[]} />);

    expect(screen.getByText("No audit logs yet.")).toBeInTheDocument();

    rerender(
      <AuditLogTable
        logs={[
          {
            created_at: "2026-01-01T12:30:00",
            event_type: "send_status",
            metadata: { details: "Sent" },
          },
        ]}
      />
    );

    expect(screen.getByText("send_status")).toBeInTheDocument();
    expect(screen.getByText("Sent")).toBeInTheDocument();
    expect(screen.queryByText("Invalid Date")).not.toBeInTheDocument();
  });

  it("DataQualityTab calculates missing, inactive, duplicate and coverage metrics", () => {
    render(<DataQualityTab recipients={recipients} />);
    expect(screen.getByText("Missing Email")).toBeInTheDocument();
    expect(screen.getByText("Inactive")).toBeInTheDocument();
    expect(screen.getByText("Duplicate Emails")).toBeInTheDocument();
    expect(screen.getByText("67%")).toBeInTheDocument();
  });

  it("ImportExportTab imports CSV and refreshes parent state", async () => {
    const user = userEvent.setup();
    api.importRecipientsCsv.mockResolvedValue({ created: 2, skipped: 1, errors: [] });
    const onImported = vi.fn();
    render(<ImportExportTab recipients={recipients} onImported={onImported} />);

    const file = new File(["name,email\nAlice,alice@example.com"], "recipients.csv", { type: "text/csv" });
    await user.upload(document.querySelector("#csv-upload"), file);
    await user.click(screen.getByRole("button", { name: "Import CSV" }));

    await waitFor(() => expect(api.importRecipientsCsv).toHaveBeenCalledWith(expect.stringContaining("Alice")));
    expect(onImported).toHaveBeenCalled();
    expect(screen.getByText("Imported 2, skipped 1")).toBeInTheDocument();
  });

  it("RecipientForm updates fields, saves, and cancels edits", async () => {
    const user = userEvent.setup();
    const setForm = vi.fn((updater) => updater({ name: "", email: "" }));
    const saveForm = vi.fn();
    const onCancel = vi.fn();
    render(<RecipientForm form={{ name: "", role: "", department: "", email: "", phone_number: "", priority: 100, notes: "", is_active: true }} setForm={setForm} saveForm={saveForm} saving={false} editing={1} onCancel={onCancel} notice="Saved" error="" />);
    expect(screen.getByText("Saved")).toBeInTheDocument();
    await user.type(screen.getByPlaceholderText("Enter name"), "Alice");
    await user.click(screen.getByRole("button", { name: "Update Recipient" }));
    expect(saveForm).toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Cancel Edit" }));
    expect(onCancel).toHaveBeenCalled();
  });

  it("RecipientTable filters, edits, refreshes, and confirms deactivate", async () => {
    const user = userEvent.setup();
    const startEdit = vi.fn();
    const toggleRecipient = vi.fn();
    const refreshRecipients = vi.fn();
    render(<RecipientTable recipients={recipients} startEdit={startEdit} toggleRecipient={toggleRecipient} refreshRecipients={refreshRecipients} />);
    await user.click(screen.getByRole("button", { name: "Refresh" }));
    expect(refreshRecipients).toHaveBeenCalled();
    await user.type(screen.getByPlaceholderText("Search..."), "Alice");
    expect(screen.getByText("Alice Parent")).toBeInTheDocument();
    await user.click(screen.getAllByRole("button", { name: "Edit" })[0]);
    expect(startEdit).toHaveBeenCalledWith(recipients[0]);
    await user.click(screen.getAllByRole("button", { name: "Deactivate" })[0]);
    expect(screen.getByText("Deactivate Recipient?")).toBeInTheDocument();
    await user.click(screen.getAllByRole("button", { name: "Deactivate" }).at(-1));
    expect(toggleRecipient).toHaveBeenCalledWith(1);
  });

  it("TestContactTab sends email, sms, and telegram tests", async () => {
    const user = userEvent.setup();

    api.sendTestEmail.mockResolvedValue({ ok: true });
    api.sendTestSMS.mockResolvedValue({
      ok: true,
      results: [{ recipient: "123", status: "pending" }],
    });
    api.getTestSMSStatus.mockResolvedValue({
      status: "delivered",
      results: [{ recipient: "123", status: "delivered" }],
      is_final: true,
    });
    api.sendTestTelegram.mockResolvedValue({ ok: true });

    vi.spyOn(globalThis.crypto, "randomUUID").mockReturnValue("corr-test");

    render(<TestContactTab recipients={recipients} />);

    await user.selectOptions(screen.getAllByRole("combobox")[1], "1");
    await user.click(screen.getByRole("button", { name: "Send Test" }));

    await waitFor(() =>
      expect(api.sendTestEmail).toHaveBeenCalledWith(
        expect.objectContaining({ to: ["alice@example.com"] })
      )
    );

    await user.selectOptions(screen.getAllByRole("combobox")[0], "sms");
    await user.click(screen.getByRole("button", { name: "Send Test" }));

    await waitFor(() =>
      expect(api.sendTestSMS).toHaveBeenCalledWith(
        expect.objectContaining({ to: ["123"] })
      )
    );

    await waitFor(() =>
      expect(screen.getByText("Test SMS delivered successfully.")).toBeInTheDocument()
    );

    expect(
      screen.getByText("Test SMS delivered successfully.").closest("div")
    ).toHaveClass("bg-emerald-950");

    await user.selectOptions(screen.getAllByRole("combobox")[0], "telegram");
    await user.click(screen.getByRole("button", { name: "Send Test" }));

    await waitFor(() => expect(api.sendTestTelegram).toHaveBeenCalled());
  });
});
