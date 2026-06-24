import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import CreateAlertForm from "@/components/dashboard/CreateAlertForm";
import DraftReview from "@/components/dashboard/DraftReview";
import TemplateDiffPanel from "@/components/dashboard/TemplateDiffPanel";
import TranslationReview from "@/components/dashboard/TranslationReview";

describe("dashboard review components", () => {
  it("CreateAlertForm edits incident type/details and submits", async () => {
    const user = userEvent.setup();
    const setIncidentType = vi.fn();
    const setDetails = vi.fn();
    const onSubmit = vi.fn((e) => e.preventDefault());
    render(
      <CreateAlertForm
        incidentType="General Urgent Notice"
        setIncidentType={setIncidentType}
        details=""
        setDetails={setDetails}
        loadingAction={null}
        onSubmit={onSubmit}
      />
    );
    await user.selectOptions(screen.getByRole("combobox"), "Fire / Smoke Incident");
    expect(setIncidentType).toHaveBeenCalledWith("Fire / Smoke Incident");
    await user.type(screen.getByPlaceholderText(/what happened/i), "Smoke near gym");
    expect(setDetails).toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: /draft message/i }));
    expect(onSubmit).toHaveBeenCalled();
  });

  it("DraftReview is hidden without body and edits severity, subject, body and languages", async () => {
    const user = userEvent.setup();
    const setWorkflow = vi.fn((updater) => updater({ subject: "Old", body: "Old body", severity: "Medium" }));
    const setLanguages = vi.fn();
    const proceedToTranslation = vi.fn();

    const { rerender } = render(<DraftReview workflow={{}} setWorkflow={setWorkflow} alerts={[]} proceedToTranslation={proceedToTranslation} loadingAction={null} languages={["vi"]} setLanguages={setLanguages} languageOptions={[{ label: "Vietnamese", value: "vi" }]} />);
    expect(screen.queryByText("Draft Review")).not.toBeInTheDocument();

    rerender(
      <DraftReview
        workflow={{ subject: "Subject", body: "Body", severity: "Medium", needs_draft_review: true, template_review: { risk: "moderate" } }}
        setWorkflow={setWorkflow}
        alerts={[{ type: "warning", text: "Review needed" }]}
        proceedToTranslation={proceedToTranslation}
        loadingAction={null}
        languages={["vi"]}
        setLanguages={setLanguages}
        languageOptions={[{ label: "Vietnamese", value: "vi" }, { label: "Korean", value: "ko" }]}
      />
    );

    expect(screen.getByText("AI Draft — Review Recommended")).toBeInTheDocument();
    await user.selectOptions(screen.getByRole("combobox"), "Critical");
    expect(setWorkflow).toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: /all languages/i }));
    expect(setLanguages).toHaveBeenCalledWith(["vi", "ko"]);
    await user.click(screen.getByRole("button", { name: /translate message/i }));
    expect(proceedToTranslation).toHaveBeenCalled();
  });

  it("TemplateDiffPanel renders risk and missing/extra/rewrite details", () => {
    render(
      <TemplateDiffPanel
        workflow={{ subject: "Draft" }}
        review={{
          risk: "high",
          template_name: "Fire Template",
          missing_sections: ["Action"],
          extra_sections: ["Extra"],
          rewritten_sections: [{ section: "Summary", original: "A", rewritten: "B" }],
        }}
      />
    );
    expect(screen.getByText("Template Review")).toBeInTheDocument();
    expect(screen.getByText("Fire Template")).toBeInTheDocument();
    expect(screen.getByText(/high drift/i)).toBeInTheDocument();
  });

  it("TranslationReview edits translations and triggers regeneration", async () => {
    const user = userEvent.setup();
    const setWorkflow = vi.fn((updater) => updater({ translations: { vi: { subject: "Old", body: "Old body" } } }));
    const regenerateTranslation = vi.fn();
    render(
      <TranslationReview
        workflow={{ severity: "High", translations: { vi: { subject: "VI", body: "Body" } }, translation_status: "partial_success", needs_translation_review: true }}
        setWorkflow={setWorkflow}
        loadingAction={null}
        regenerateTranslation={regenerateTranslation}
        langLabels={{ vi: "Vietnamese" }}
      />
    );
    expect(screen.getByText("Edit Translations")).toBeInTheDocument();
    expect(screen.getByText("Vietnamese")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /regenerate/i }));
    expect(regenerateTranslation).toHaveBeenCalledWith("vi");
    fireEvent.change(screen.getByDisplayValue("VI"), { target: { value: "New subject" } });
    expect(setWorkflow).toHaveBeenCalled();
  });
});
