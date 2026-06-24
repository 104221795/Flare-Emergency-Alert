"use client";

import { useState } from "react";
import SidebarTabs from "./SidebarTabs";
import HistoryTab from "./HistoryTab";
import DraftsTab from "./DraftsTab";
import DeletedTab from "./DeletedTab";

export default function Sidebar(props) {
  const [activeTab, setActiveTab] =
    useState("history");

  return (
    <aside className="order-2 rounded-2xl border border-slate-800 bg-slate-900 p-4 min-[1103px]:order-1">
      <SidebarTabs
        activeTab={activeTab}
        setActiveTab={setActiveTab}
      />

      {activeTab === "history" && (
        <HistoryTab {...props} />
      )}

      {activeTab === "queue" && (
        <DraftsTab {...props} />
      )}

      {activeTab === "deleted" && (
        <DeletedTab {...props} />
      )}
    </aside>
  );
}