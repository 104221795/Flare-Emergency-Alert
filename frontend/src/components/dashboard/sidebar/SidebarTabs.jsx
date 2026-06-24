export default function SidebarTabs({
  activeTab,
  setActiveTab,
}) {
  const tabs = [
    ["history", "History"],
    ["queue", "Unsent Drafts"],
    ["deleted", "Deleted"],
  ];

  return (
    <div className="mb-4 grid grid-cols-3 gap-2">
      {tabs.map(([key, label]) => (
        <button
          key={key}
          onClick={() =>
            setActiveTab(key)
          }
          className={`rounded-xl px-3 py-2 text-sm font-medium transition ${
            activeTab === key
              ? "bg-red-600 text-white"
              : "border border-slate-700 bg-slate-950 hover:border-slate-500 hover:bg-slate-800"
          }`}
        >
          {label}
        </button>
      ))}
    </div>
  );
}