"use client";

import { useState } from "react";
import { api } from "@/lib/api";

const TEST_SMS_POLL_INTERVAL_MS = 1000;
const TEST_SMS_POLL_TIMEOUT_MS = 10000;

function getTestRecipientPayload(channel, selected) {
  if (channel === "email") {
    return [selected?.email];
  }

  if (channel === "sms") {
    return [selected?.phone_number];
  }

  return [];
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function getSmsResultStatus(result) {
  const rows = result?.results || [];

  const rowStatus = rows
    .map((row) => String(row?.status || "").toLowerCase())
    .find(Boolean);

  return String(result?.status || rowStatus || "").toLowerCase();
}

function getSmsTestNotice(result) {
  const status = getSmsResultStatus(result);

  if (status === "delivered") {
    return {
      tone: "success",
      message: "Test SMS delivered successfully.",
    };
  }

  if (status === "failed") {
    return {
      tone: "error",
      message: "Test SMS failed. Check the SMS gateway or phone logs.",
    };
  }

  return {
    tone: "pending",
    message: "Sent test SMS. Waiting for delivery status...",
  };
}

function getNoticeClasses(tone) {
  if (tone === "success") {
    return "border-emerald-800 bg-emerald-950 text-emerald-200";
  }

  if (tone === "error") {
    return "border-red-800 bg-red-950 text-red-200";
  }

  if (tone === "warning") {
    return "border-amber-800 bg-amber-950 text-amber-200";
  }

  return "border-slate-700 bg-slate-800 text-slate-200";
}

async function waitForTestSmsStatus(correlationId) {
  const startedAt = Date.now();

  while (Date.now() - startedAt < TEST_SMS_POLL_TIMEOUT_MS) {
    const statusResult = await api.getTestSMSStatus(correlationId);

    if (statusResult?.is_final) {
      return statusResult;
    }

    await sleep(TEST_SMS_POLL_INTERVAL_MS);
  }

  return null;
}

export default function TestContactTab({ recipients }) {
  const [recipientId, setRecipientId] = useState("");
  const [channel, setChannel] = useState("email");
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState(null);

  const selected =
    recipients.find((row) => String(row.id) === String(recipientId)) || null;

  const usesRecipient = channel === "email" || channel === "sms";

  async function runTest() {
    setLoading(true);
    setNotice(null);

    try {
      if (usesRecipient && !selected) {
        throw new Error("Choose a recipient first.");
      }

      if (channel === "email" && !selected?.email) {
        throw new Error("Recipient has no email.");
      }

      if (channel === "sms" && !selected?.phone_number) {
        throw new Error("Recipient has no phone number.");
      }

      const correlationId = crypto.randomUUID();

      const payload = {
        to: getTestRecipientPayload(channel, selected),
        subject: "Flare Test Alert",
        message: "This is a system test message from Flare.",
        translations: {},
        severity: "Low",
        correlation_id: correlationId,
      };

      if (channel === "email") {
        await api.sendTestEmail(payload);
        setNotice({
          tone: "success",
          message: "Test email sent successfully.",
        });
        return;
      }

      if (channel === "sms") {
        const result = await api.sendTestSMS(payload);
        setNotice(getSmsTestNotice(result));

        const statusResult = await waitForTestSmsStatus(correlationId);

        if (statusResult) {
          setNotice(getSmsTestNotice(statusResult));
          return;
        }

        setNotice({
          tone: "error",
          message:
            "Test SMS failed",
        });
        return;
      }

      if (channel === "telegram") {
        await api.sendTestTelegram(payload);
        setNotice({
          tone: "success",
          message: "Test Telegram message sent to the configured group.",
        });
      }
    } catch (err) {
      setNotice({
        tone: "error",
        message: err.message,
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-5 rounded-2xl border border-slate-800 bg-slate-900 p-6">
      <h2 className="text-lg font-semibold">Test Contact</h2>

      {notice && (
        <div
          className={`rounded-xl border p-3 text-sm ${getNoticeClasses(
            notice.tone
          )}`}
        >
          {notice.message}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <select
          value={channel}
          onChange={(event) => setChannel(event.target.value)}
          className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-4 py-3"
        >
          <option value="email">Email recipient</option>
          <option value="sms">SMS recipient</option>
          <option value="telegram">Telegram group</option>
        </select>

        {usesRecipient && (
          <select
            value={recipientId}
            onChange={(event) => setRecipientId(event.target.value)}
            className="cursor-pointer rounded-xl border border-slate-700 bg-slate-950 px-4 py-3"
          >
            <option value="">Select recipient</option>
            {recipients.map((recipient) => (
              <option key={recipient.id} value={recipient.id}>
                {recipient.name}
              </option>
            ))}
          </select>
        )}
      </div>

      {usesRecipient && selected && (
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300">
          <p>
            <strong>Name:</strong> {selected.name}
          </p>
          <p>
            <strong>Email:</strong> {selected.email || "None"}
          </p>
          <p>
            <strong>Phone:</strong> {selected.phone_number || "None"}
          </p>
        </div>
      )}

      {channel === "telegram" && (
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300">
          Telegram tests are sent to the official group configured by
          <code className="mx-1 rounded bg-slate-800 px-1">TELEGRAM_CHAT_ID</code>
          in the backend environment.
        </div>
      )}

      <button
        onClick={runTest}
        disabled={loading}
        className="cursor-pointer rounded-xl bg-red-600 px-5 py-3 font-semibold hover:bg-red-500 disabled:opacity-50"
      >
        {loading ? "Sending..." : "Send Test"}
      </button>
    </div>
  );
}