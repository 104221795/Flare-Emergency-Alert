export default function RecipientScopeSelector({
  scopeSearch,
  setScopeSearch,
  showSearch,
  recipientOptions,
  recipientScope,
  setRecipientScope,
  filteredDepartments,
  allSelected,
  allDepartmentValues,
}) {
  return (
    <div className="mt-5">
      <p id="recipient-scope-label" className="mb-2 text-xs uppercase tracking-wide text-slate-400">
        Recipient Scope
      </p>

      {showSearch && (
        <input
          aria-label="Search departments"
          value={scopeSearch}
          onChange={(e) => setScopeSearch(e.target.value)}
          placeholder="Search departments..."
          className="mb-3 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm outline-none focus:border-red-500"
        />
      )}

      <div
        className="flex max-h-45 flex-wrap gap-2 overflow-y-auto pr-1"
        aria-labelledby="recipient-scope-label"
      >
        <button
          type="button"
          aria-pressed={allSelected}
          onClick={() => setRecipientScope(["all"])}
          className={`rounded-full px-4 py-2 text-sm font-medium transition ${
            allSelected
              ? "bg-red-600 text-white"
              : "border border-slate-700 bg-slate-950 hover:bg-slate-800"
          }`}
        >
          Entire School ({recipientOptions.length})
        </button>

        {filteredDepartments.map(([dept, count]) => {
          const value = `department:${dept}`;
          const active = allSelected || recipientScope.includes(value);

          return (
            <button
              key={dept}
              type="button"
              aria-pressed={active}
              onClick={() => {
                if (allSelected) {
                  setRecipientScope([value]);
                  return;
                }

                let next = recipientScope.includes(value)
                  ? recipientScope.filter((item) => item !== value)
                  : [...recipientScope, value];

                if (next.length === allDepartmentValues.length) {
                  next = ["all"];
                }

                if (!next.length) {
                  next = ["all"];
                }

                setRecipientScope(next);
              }}
              className={`rounded-full px-4 py-2 text-sm font-medium transition ${
                active
                  ? "bg-red-600 text-white"
                  : "border border-slate-700 bg-slate-950 hover:bg-slate-800"
              }`}
            >
              {dept} ({count})
            </button>
          );
        })}
      </div>
    </div>
  );
}
