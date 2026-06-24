export default function RecipientForm({
  form,
  setForm,
  saveForm,
  saving,
  editing,
  onCancel,
  notice,
  error,
}) {
  function update(key, value) {
    setForm((prev) => ({
      ...prev,
      [key]: value,
    }));
  }

  const fields = [
    ["name", "Name", "text"],
    ["department", "Department", "text"],
    ["email", "Email", "email"],
    ["phone_number", "Phone Number", "text"],
  ];

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-xl font-semibold">
            {editing
              ? "Edit Recipient"
              : "Add Recipient"}
          </h2>

          <p className="mt-1 text-sm text-slate-400">
            {editing
              ? "Update recipient email and contact details."
              : "Create a new recipient for alerts."}
          </p>
        </div>

        {editing && (
          <button
            onClick={onCancel}
            disabled={saving}
            className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 cursor-pointer disabled:opacity-50"
          >
            Cancel Edit
          </button>
        )}
      </div>

      {notice && (
        <div className="mt-4 rounded-xl bg-emerald-950 p-3 text-sm text-emerald-300">
          {notice}
        </div>
      )}

      {error && (
        <div className="mt-4 rounded-xl bg-red-950 p-3 text-sm text-red-300">
          {error}
        </div>
      )}

      <div className="mt-5 grid gap-4 sm:grid-cols-2">
        {fields.map(([key, label, type]) => (
          <div key={key} className="space-y-1">
            <label className="text-sm font-medium text-slate-300">
              {label}
            </label>

            <input
              type={type}
              inputMode={key === "phone_number" ? "tel" : undefined}
              pattern={key === "phone_number" ? "\\+?[0-9\\s-]{7,20}" : undefined}
              value={form[key] || ""}
              onChange={(e) =>
                update(key, e.target.value)
              }
              placeholder={`Enter ${label.toLowerCase()}`}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-red-500"
            />
          </div>
        ))}
      </div>

      <div className="mt-4 space-y-1">
        <label className="text-sm font-medium text-slate-300">
          Notes
        </label>

        <textarea
          value={form.notes || ""}
          onChange={(e) =>
            update("notes", e.target.value)
          }
          placeholder="Additional notes..."
          className="min-h-32 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 outline-none focus:border-red-500"
        />
      </div>

      <button
        onClick={saveForm}
        disabled={saving}
        className="mt-5 rounded-xl bg-red-600 px-5 py-3 font-semibold hover:bg-red-500 cursor-pointer disabled:opacity-50"
      >
        {saving
          ? "Saving..."
          : editing
          ? "Update Recipient"
          : "Create Recipient"}
      </button>
    </div>
  );
}