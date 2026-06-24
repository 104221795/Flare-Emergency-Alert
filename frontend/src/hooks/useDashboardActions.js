"use client";

import { api } from "@/lib/api";
import {
  emptyWorkflow,
  LANG_LABELS,
} from "@/lib/workflow";
import {
  getAvailableDispatchPlatforms,
  resolveSelectedDispatchPlatforms,
} from "@/lib/platformSelection";

export default function useDashboardActions({
  incidentType,
  details,
  setDetails = () => {},
  recipientScope,
  recipientOptions,
  languages,
  workflow,
  setWorkflow,
  setLoadingAction,
  setError,
  setNotice,
  setDispatchNotice,
  loadConversations,
}) {
  function clearMessages() {
    setError("");
    setNotice("");
    setDispatchNotice("");
  }

  function getErrorMessage(err) {
    if (!err) return "Unknown error.";

    if (typeof err === "string")
      return err;

    if (
      typeof err.message === "string"
    )
      return err.message;

    if (
      typeof err.detail === "string"
    )
      return err.detail;

    if (
      typeof err.error === "string"
    )
      return err.error;

    try {
      return JSON.stringify(err);
    } catch {
      return "Unexpected error.";
    }
  }

  async function runWorkflow(e) {
    e?.preventDefault?.();

    if (!details.trim()) {
      setError("Please enter incident details.");
      return;
    }

    clearMessages();
    setLoadingAction("draft");

    try {
      const data =
        await api.runDraftWorkflow({
          incident_type:
            incidentType,
          details:
            details.trim(),
          languages,
          recipient_scope:
            recipientScope.includes("all")
              ? "all"
              : recipientScope.join(","),
        });

      if (!data.subject || !data.body) {
        throw new Error(
          "Workflow did not return draft content."
        );
      }

      setWorkflow({
        ...emptyWorkflow(),
        ...data,
      });

      await loadConversations();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoadingAction(null);
    }
  }

  async function loadConversation(
    conversationId,
    options = {}
  ) {
    clearMessages();

    try {
      const data =
        await api.getConversation(
          conversationId
        );

      const restored =
        emptyWorkflow();

      restored.fallback_platforms = [];

      const refreshPlatforms =
        options.refreshPlatforms !== false;

      restored.conversation_id =
        data.conversation_id;

      const translations = {};
      let restoredDetails = "";

      for (const message of data.messages || []) {
        if (
          message.correlation_id &&
          !restored.correlation_id
        ) {
          restored.correlation_id =
            message.correlation_id;
        }

        if (
          message.type === "input" &&
          !restoredDetails
        ) {
          restoredDetails =
            message.body || "";
        }

        if (message.type === "draft") {
          restored.subject =
            message.subject || "";
          restored.body =
            message.body || "";
          restored.severity =
            message.severity ||
            "Medium";
        }

        if (
          message.type ===
            "translation" &&
          message.language
        ) {
          translations[
            message.language
          ] = {
            subject:
              message.subject || "",
            body:
              message.body || "",
          };
        }

        if (
          message.type ===
            "email_sent"
        ) {
          const status =
            message.status || "sent";

          restored.delivery_attempts.push({
            results: {
              email: {
                ok: ["sent", "delivered", "success"].includes(
                  String(status).toLowerCase()
                ),
                created_at:
                  message.created_at,
                results: [
                  {
                    recipient: null,
                    status,
                  },
                ],
              },
            },
          });
        }

        if (message.type === "sms_sent") {
          const status = String(
            message.status || "pending"
          ).toLowerCase();

          restored.delivery_attempts.push({
            results: {
              sms: {
                ok: !["failed", "error"].includes(status),
                created_at: message.created_at,
                results: [
                  {
                    recipient: message.body || null,
                    status,
                    message_id: message.external_id || null,
                  },
                ],
              },
            },
          });
        }

        if (
          message.type ===
            "telegram_sent"
        ) {
          const status =
            message.status || "sent";

          restored.delivery_attempts.push({
            results: {
              telegram: {
                ok: ["sent", "delivered", "success"].includes(
                  String(status).toLowerCase()
                ),
                created_at:
                  message.created_at,
                results: [
                  {
                    recipient: null,
                    status,
                  },
                ],
              },
            },
          });
        }
      }

      if (!refreshPlatforms) {
        restored.planned_platforms =
          workflow.planned_platforms || [];

        restored.fallback_platforms =
          workflow.fallback_platforms || [];
      } else if (!restored.planned_platforms.length) {
        const platforms =
          await api.getAvailablePlatforms();

        restored.planned_platforms =
          platforms.planned_platforms || [];

        restored.fallback_platforms =
          platforms.fallback_platforms || [];
      } else if (
        restored.planned_platforms.includes(
          "email"
        ) &&
        !restored.planned_platforms.includes(
          "telegram"
        )
      ) {
        restored.fallback_platforms = [
          "telegram",
        ];
      }

      restored.translations = translations;

      restored.translation_status =
        Object.keys(translations).length
          ? "loaded"
          : "skipped";

      const recipientCount =
        recipientScope.includes("all")
          ? recipientOptions.length
          : recipientOptions.filter((row) =>
              recipientScope.includes(
                `department:${row.department}`
              )
            ).length;

      restored.dispatch_estimate = {
        total_recipients: recipientCount,
        estimated_total_cost:
          recipientCount * 0.02,
      };

      setDetails(restoredDetails);
      setWorkflow(restored);
      setNotice(
        "Incident loaded."
      );
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  async function proceedToTranslation() {
    clearMessages();
    setLoadingAction("translate");

    try {
      const existing = Object.keys(
        workflow.translations || {}
      );

      const missingLanguages =
        languages.filter(
          (lang) =>
            !existing.includes(lang)
        );

      if (!missingLanguages.length) {
        setNotice(
          "All selected languages are already translated."
        );
        setLoadingAction(null);
        return;
      }

      const data =
        await api.runTranslationWorkflow({
          conversation_id:
            workflow.conversation_id,
          correlation_id:
            workflow.correlation_id,
          subject: workflow.subject,
          body: workflow.body,
          languages:
            missingLanguages,
        });

      setWorkflow((prev) => ({
        ...prev,
        translations: {
          ...prev.translations,
          ...(data.translations ||
            {}),
        },
        translation_status:
          data.translation_status ||
          "failed",
        needs_translation_review:
          data.needs_translation_review ||
          false,
      }));
    } catch (err) {
      setError(
        getErrorMessage(err)
      );
    } finally {
      setLoadingAction(null);
    }
  }

  async function regenerateTranslation(
    lang
  ) {
    clearMessages();
    setLoadingAction("translate");

    try {
      const data =
        await api.regenerateTranslation(
          {
            subject:
              workflow.subject,
            body: workflow.body,
            languages: [lang],
            correlation_id:
              workflow.correlation_id,
            conversation_id:
              workflow.conversation_id,
          }
        );

      const nextMessage =
        data.translations?.[lang];

      if (!nextMessage) {
        throw new Error(
          `No regenerated translation returned for ${
            LANG_LABELS[lang] ||
            lang
          }.`
        );
      }

      setWorkflow((prev) => ({
        ...prev,
        translations: {
          ...prev.translations,
          [lang]:
            nextMessage,
        },
      }));
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoadingAction(null);
    }
  }

  async function runDryRunSend(
    sendMode = "all"
  ) {
    clearMessages();
    setLoadingAction("test");

    try {
      const testSubject =
        `[TEST ALERT - DO NOT DISTRIBUTE] ${workflow.subject}`;

      const testMessage =
        "[TEST MESSAGE]";

      const availablePlatforms =
        getAvailableDispatchPlatforms(workflow);

      const selectedPlatforms =
        resolveSelectedDispatchPlatforms(sendMode, availablePlatforms);

      const promises = [];

      if (selectedPlatforms.includes("email")) {
        promises.push(
          api.sendTestEmail({
            subject: testSubject,
            message: testMessage,
            translations: workflow.translations || {},
            severity: workflow.severity,
            correlation_id: workflow.correlation_id,
          })
        );
      }

      if (selectedPlatforms.includes("sms")) {
        promises.push(
          api.sendTestSMS({
            subject: testSubject,
            message: testMessage,
            translations: workflow.translations || {},
            severity: workflow.severity,
            correlation_id: workflow.correlation_id,
          })
        );
      }

      if (selectedPlatforms.includes("telegram")) {
        promises.push(
          api.sendTestTelegram({
            subject: testSubject,
            message: testMessage,
            translations: workflow.translations || {},
            severity: workflow.severity,
            correlation_id: workflow.correlation_id,
          })
        );
      }

      if (!promises.length) {
        throw new Error("No test channel available for the selected send mode.");
      }

      await Promise.all(promises);

      setDispatchNotice(
        "Dry-run test sent successfully."
      );
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoadingAction(null);
    }
  }

  async function approveAndSend(
    sendMode = "all",
    confirmationText = ""
  ) {
    if (
      !workflow.planned_platforms
        ?.length
    ) {
      setError(
        "No planned platforms available for dispatch."
      );
      return;
    }

    const availablePlatforms =
      getAvailableDispatchPlatforms(workflow);

    const selectedPlatforms =
      resolveSelectedDispatchPlatforms(sendMode, availablePlatforms);

    clearMessages();
    setLoadingAction("send");

    try {

      await api.approveWorkflow({
        conversation_id:
          workflow.conversation_id,

        correlation_id:
          workflow.correlation_id,
      });

      const data =
        await api.dispatchWorkflow(
          {
            conversation_id:
              workflow.conversation_id,

            subject:
              workflow.subject,

            body: workflow.body,

            severity:
              workflow.severity,

            translations:
              workflow.translations,

            correlation_id:
              workflow.correlation_id,

            planned_platforms:
              selectedPlatforms,

            recipient_scope:
              recipientScope.includes("all")
                ? "all"
                : recipientScope.join(","),

            confirmation_text:
              confirmationText,
          }
        );

      setWorkflow((prev) => ({
        ...prev,

        last_delivery:
          data.delivery_result ||
          data.last_delivery ||
          prev.last_delivery ||
          null,

        delivery_attempts:
          data.delivery_attempts ||
          prev.delivery_attempts ||
          [],

        monitor:
          data.monitor ||
          prev.monitor,
      }));

      setDispatchNotice(
        data.ok
          ? "Dispatch completed."
          : "Dispatch finished with issues."
      );

      await loadConversations();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoadingAction(null);
    }
  }

  async function historyAction(
    action,
    conv
  ) {
    try {
      if (action === "pin")
        await api.pinConversation(
          conv.conversation_id
        );

      if (action === "unpin")
        await api.unpinConversation(
          conv.conversation_id
        );

      if (
        action ===
        "highlight"
      )
        await api.highlightConversation(
          conv.conversation_id
        );

      if (
        action ===
        "unhighlight"
      )
        await api.unhighlightConversation(
          conv.conversation_id
        );

      if (
        action === "delete"
      )
        await api.deleteConversation(
          conv.conversation_id
        );

      if (
        action ===
        "restore"
      )
        await api.restoreConversation(
          conv.conversation_id
        );

      await loadConversations();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  return {
    runWorkflow,
    loadConversation,
    proceedToTranslation,
    regenerateTranslation,
    runDryRunSend,
    approveAndSend,
    historyAction,
  };
}
