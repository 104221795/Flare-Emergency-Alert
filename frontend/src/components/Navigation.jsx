"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Bell, BarChart3, History, Settings } from "lucide-react";
import {
  getCurrentUser,
  isOperatorOrAdmin,
  isSuperAdmin,
} from "@/lib/auth";

/**
 * Navigation Component
 * Renders the main horizontal or vertical navigation links.
 * Hydration-safe: does not read localStorage during the first browser render.
 */
export default function Navigation({ variant = "horizontal" }) {
  const pathname = usePathname();
  const isTest = process.env.NODE_ENV === "test";

  const [hydrated, setHydrated] = useState(isTest);
  const [user, setUser] = useState(() => {
    if (!isTest) return null;
    return getCurrentUser();
  });

  useEffect(() => {
    setUser(getCurrentUser());
    setHydrated(true);
  }, []);

  const activePath = hydrated ? pathname : "";

  const canOperate = hydrated && isOperatorOrAdmin(user);
  const canAdmin = hydrated && isSuperAdmin(user);
  const canViewHistory = hydrated && isOperatorOrAdmin(user);

  const itemClass = (path) =>
    `rounded-xl px-3 py-2 text-sm font-semibold transition cursor-pointer ${
      variant === "vertical" ? "w-full text-left" : ""
    } ${
      activePath === path
        ? "bg-red-600 text-white"
        : "border border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white"
    }`;

  return (
    <nav
      className={
        variant === "vertical"
          ? "flex flex-col gap-2"
          : "flex gap-2 whitespace-nowrap"
      }
    >
      {canOperate && (
        <Link href="/dashboard" className={itemClass("/dashboard")}>
          <span className="flex items-center gap-2">
            <Bell size={16} />
            Send Alert
          </span>
        </Link>
      )}

      {canViewHistory && (
        <Link href="/history" className={itemClass("/history")}>
          <span className="flex items-center gap-2">
            <History size={16} />
            History
          </span>
        </Link>
      )}

      {canOperate && (
        <Link href="/monitor" className={itemClass("/monitor")}>
          <span className="flex items-center gap-2">
            <BarChart3 size={16} />
            Monitor
          </span>
        </Link>
      )}

      {canAdmin && (
        <Link href="/admin" className={itemClass("/admin")}>
          <span className="flex items-center gap-2">
            <Settings size={16} />
            Admin
          </span>
        </Link>
      )}
    </nav>
  );
}