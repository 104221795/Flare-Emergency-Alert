"use client";

import { useState } from "react";
import { api } from "@/lib/api";

const MAX_IMPORT_CSV_CHARS = 200_000;
const MAX_VISIBLE_IMPORT_ERRORS = 5;

function readFileText(file) {
  if (typeof file.text === "function") {
    return file.text();
  }

  return new Promise((resolve, reject) => {
    const reader = new FileReader();

    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(reader.error || new Error("Could not read CSV file."));
    reader.readAsText(file);
  });
}

export default function ImportExportTab({
  recipients,
  onImported,
}) {
  const [file, setFile] = useState(null);
  const [notice, setNotice] =
    useState("");
  const [error, setError] =
    useState("");
  const [importErrors, setImportErrors] =
    useState([]);
  const [loading, setLoading] =
    useState(false);

  function escapeCsvCell(value) {
    const raw = String(value ?? "");
    const safe = /^[=+\-@\t\r]/.test(raw) ? `'${raw}` : raw;

    return `"${safe.replaceAll('"', '""')}"`;
  }

  function buildCsvRow(values) {
    return values.map(escapeCsvCell).join(",");
  }

  function downloadTemplate() {
    const template =
      buildCsvRow([
        "name",
        "department",
        "email",
        "phone_number",
        "notes",
      ]) + "\n";

    const blob = new Blob(
      [template],
      { type: "text/csv" }
    );

    const url =
      URL.createObjectURL(blob);

    const a =
      document.createElement("a");

    a.href = url;
    a.download =
      "flare_template.csv";
    a.click();

    URL.revokeObjectURL(url);
  }

  function exportCurrent() {
    const rows = recipients.map(
      (r) =>
        buildCsvRow([
          r.name || "",
          r.department || "",
          r.email || "",
          r.phone_number || "",
          r.notes || "",
        ])
    );

    const csv =
      buildCsvRow([
        "name",
        "department",
        "email",
        "phone_number",
        "notes",
      ]) +
      "\n" +
      rows.join("\n");

    const blob = new Blob(
      [csv],
      { type: "text/csv" }
    );

    const url =
      URL.createObjectURL(blob);

    const a =
      document.createElement("a");

    a.href = url;
    a.download =
      "flare_recipients.csv";
    a.click();

    URL.revokeObjectURL(url);
  }

  async function runImport() {
    if (!file) {
      setError(
        "Please choose a CSV file first."
      );
      return;
    }

    if (!file.name.toLowerCase().endsWith(".csv")) {
      setError("Please upload a .csv file.");
      return;
    }

    setLoading(true);
    setNotice("");
    setError("");
    setImportErrors([]);

    try {
      const text =
        await readFileText(file);

      if (text.length > MAX_IMPORT_CSV_CHARS) {
        setError(
          "CSV file is too large. Please split it into smaller imports."
        );
        return;
      }

      const res =
        await api.importRecipientsCsv(
          text
        );

      let message =
        `Imported ${res.created}, skipped ${res.skipped}`;

      if (
        res.errors &&
        res.errors.length
      ) {
        message += `, ${res.errors.length} error(s)`;
        setImportErrors(res.errors);
      }

      setNotice(message);
      setFile(null);

      if (onImported) {
        await onImported();
      }

      const input =
        document.getElementById(
          "csv-upload"
        );

      if (input) input.value = "";
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 space-y-6">
      <h2 className="text-lg font-semibold">
        Import / Export
      </h2>

      {notice && (
        <div className="rounded-xl border border-emerald-900 bg-emerald-950/40 p-3 text-sm text-emerald-200" role="status">
          {notice}
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-red-900 bg-red-950/50 p-3 text-sm text-red-200" role="alert">
          {error}
        </div>
      )}

      {!!importErrors.length && (
        <div className="rounded-xl border border-amber-900 bg-amber-950/30 p-3 text-sm text-amber-100">
          <p className="font-semibold">
            Import warnings
          </p>
          <ul className="mt-2 list-disc space-y-1 pl-5">
            {importErrors.slice(0, MAX_VISIBLE_IMPORT_ERRORS).map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          {importErrors.length > MAX_VISIBLE_IMPORT_ERRORS && (
            <p className="mt-2 text-amber-200">
              Showing first {MAX_VISIBLE_IMPORT_ERRORS} of {importErrors.length} warnings.
            </p>
          )}
        </div>
      )}

      <div className="flex flex-wrap gap-3">
        <button
          onClick={
            downloadTemplate
          }
          className="rounded-xl border border-slate-700 px-4 py-2 hover:bg-slate-800 cursor-pointer"
        >
          Download Template
        </button>

        <button
          onClick={exportCurrent}
          className="rounded-xl bg-red-600 px-4 py-2 hover:bg-red-500 cursor-pointer"
        >
          Export CSV
        </button>
      </div>

      <div className="rounded-xl border border-dashed border-slate-700 bg-slate-950 p-5 space-y-4">
        <div>
          <p className="font-medium">
            Upload CSV File
          </p>

          <p className="text-sm text-slate-400 mt-1">
            Use the template for best results.
          </p>
        </div>

        <input
          id="csv-upload"
          type="file"
          accept=".csv"
          onChange={(e) => {
            setFile(e.target.files?.[0] || null);
            setNotice("");
            setError("");
            setImportErrors([]);
          }}
          className="block w-full text-sm file:mr-4 file:rounded-lg file:border-0 file:bg-slate-800 file:px-4 file:py-2 file:text-white hover:file:bg-slate-700"
        />

        {file && (
          <p className="text-sm text-slate-300">
            Selected: {file.name}
          </p>
        )}

        <button
          onClick={runImport}
          disabled={loading}
          className="rounded-xl border border-slate-700 px-4 py-2 hover:bg-slate-800 cursor-pointer disabled:opacity-50"
        >
          {loading
            ? "Importing..."
            : "Import CSV"}
        </button>
      </div>
    </div>
  );
}
