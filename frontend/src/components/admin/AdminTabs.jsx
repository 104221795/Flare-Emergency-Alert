export default function AdminTabs({
  tab,
  setTab,
  vertical = false,
}) {
  const tabs = [
    "add",
    "database",
    "import",
    "quality",
    "test",
    "audit",
    "admins",
  ];

  const labelMap = {
    add: "Add",
    database: "Database",
    import: "Import / Export",
    quality: "Data Quality",
    test: "Test Contact",
    audit: "Audit Log",
    admins: "Admin Accounts",
  };

  return (
    <div className={
      vertical
        ? "flex flex-col gap-2"
        : "flex gap-2 overflow-x-auto pb-2 scrollbar-hide"
    }>
      {tabs.map((item) => (
        <button
          key={item}
          onClick={() => setTab(item)}
          className={`${
            vertical
              ? "w-full text-left rounded-xl px-4 py-3"
              : "shrink-0 whitespace-nowrap rounded-full px-4 py-2"
          } text-sm font-medium transition cursor-pointer ${
            tab === item
              ? "bg-red-600 text-white shadow-md"
              : "bg-slate-900 border border-slate-700 text-slate-300 hover:bg-slate-800"
          }`}
        >
          {labelMap[item]}
        </button>
      ))}
    </div>
  );
}