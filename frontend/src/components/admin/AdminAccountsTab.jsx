"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { getCurrentUser } from "@/lib/auth";

export default function AdminAccountsTab() {
  const currentUser = getCurrentUser();

  const [admins, setAdmins] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [roleChanges, setRoleChanges] = useState([]);

  const [updatingId, setUpdatingId] = useState(null);
  const [savedId, setSavedId] = useState(null);

  const [confirmOpen, setConfirmOpen] = useState(false);
  const [targetAdmin, setTargetAdmin] = useState(null);
  const [targetRole, setTargetRole] = useState("");
  const [confirmInput, setConfirmInput] = useState("");

  async function loadAdmins() {
    try {
      setLoading(true);
      setError("");

      const data = await api.getAdmins();
      setAdmins(data);
    } catch (err) {
      setError(err.message || "Failed to load admins");
    } finally {
      setLoading(false);
    }
  }

  async function loadRoleChanges() {
    try {
        const logs = await api.getAuditLogs();

        const roleLogs = logs.filter(
        (log) => log.event_type === "admin_role_update"
        );

        setRoleChanges(roleLogs);
    } catch (err) {
        console.error("Failed to load role change history", err);
    }
  }

  function getLogMeta(log) {
    return log.meta_data || log.metadata || {};
  }

  function getAdminRoleHistory(adminId) {
    return roleChanges
        .filter((log) => {
        const meta = getLogMeta(log);
        return String(meta.target_admin_id) === String(adminId);
        })
        .slice(0, 3);
  }

  function formatActor(actor) {
    if (!actor) return "Unknown";

    return actor
        .replace("(super_admin)", "(Super Admin)")
        .replace("(operator)", "(Operator)")
        .replace("(viewer)", "(Viewer)");
  }

  function formatDate(value) {
    if (!value) return "";

    try {
        return new Date(value).toLocaleString();
    } catch {
        return value;
    }
  }

  function handleRoleChange(id, newRole) {
    const admin = admins.find(a => a.id === id);

    if (
        admin.role === "super_admin" &&
        newRole !== "super_admin" &&
        countSuperAdmins() <= 1
    ) {
        alert("You cannot remove the last Super Admin.");
        return;
    }

    setTargetAdmin(admin);
    setTargetRole(newRole);
    setConfirmInput("");
    setConfirmOpen(true);
  }

  async function confirmRoleChange() {
    if (!targetAdmin) return;

    // Extra protection for Super Admin promotion
    if (targetRole === "super_admin") {
        if (confirmInput !== "PROMOTE") {
        alert("Type PROMOTE to confirm");
        return;
        }
    }

    try {
        setUpdatingId(targetAdmin.id);

        await api.updateAdminRole(targetAdmin.id, targetRole);

        setAdmins((prev) =>
        prev.map((a) =>
            a.id === targetAdmin.id
            ? { ...a, role: targetRole }
            : a
        )
        );

        setSuccess(
        `Updated ${targetAdmin.username}'s role to ${formatRole(targetRole)}.`
        );

        setSavedId(targetAdmin.id);

        setTimeout(() => {
        setSavedId(null);
        setSuccess("");
        }, 2500);

        await loadRoleChanges();

        setConfirmOpen(false);

    } catch (err) {
        alert(err.message || "Failed to update role");
        await loadAdmins();
    } finally {
        setUpdatingId(null);
    }
  }

  function formatRole(role) {
    if (role === "super_admin") return "Super Admin";
    if (role === "operator") return "Operator";
    return "Viewer";
  }

  function isLastSuperAdmin(admin) {
    return (
        admin.role === "super_admin" &&
        countSuperAdmins() === 1
    );
  }

  function getRoleBadge(role) {
    if (role === "super_admin") {
        return "bg-red-600/20 text-red-400 border border-red-600/30";
    }
    if (role === "operator") {
        return "bg-blue-600/20 text-blue-400 border border-blue-600/30";
    }
    return "bg-slate-700 text-slate-300 border border-slate-600";
  }

  function countSuperAdmins() {
    return admins.filter(a => a.role === "super_admin").length;
  }

  useEffect(() => {
    loadAdmins();
    loadRoleChanges();
  }, []);

  const [page, setPage] = useState(1);
  const pageSize = 6;

  const pages = Math.max(1, Math.ceil(admins.length / pageSize));
  const visibleAdmins = admins.slice((page - 1) * pageSize, page * pageSize);

  if (loading) {
    return <div className="text-slate-400">Loading admins...</div>;
  }

  if (error) {
    return <div className="text-red-400">{error}</div>;
  }

  return (
    <>
        <div className="space-y-4">
            {success && (
                <div className="rounded-xl border border-emerald-900 bg-emerald-950/40 p-3 text-emerald-200 text-sm">
                {success}
                </div>
            )}

            <div>
                <h2 className="text-xl font-semibold text-white">
                Admin Accounts
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                Manage account roles
                </p>
            </div>

            <div className="hidden md:block overflow-x-auto rounded-xl border border-slate-800">
                <table className="w-full text-sm border-collapse">
                <thead className="bg-slate-950 text-slate-300 text-xs uppercase tracking-wide border-b border-slate-800">
                    <tr>
                    <th className="px-4 py-3 text-left">Username</th>
                    <th className="px-4 py-3 text-left">Email</th>
                    <th className="px-4 py-3 text-left">Role</th>
                    </tr>
                </thead>

                <tbody>
                    {visibleAdmins.map((admin) => {
                    const isSelf = currentUser?.id === admin.id;

                    return (
                        <tr
                        key={admin.id}
                        className="border-t border-slate-800 hover:bg-slate-900/60 transition"
                        >
                        <td className="p-3 text-white font-medium">
                            {admin.username}
                        </td>

                        <td className="p-3 text-slate-400">
                            {admin.email}
                        </td>

                        <td className="p-3">
                            <div className="flex items-center gap-3">

                                {/* ROLE BADGE */}
                                <span
                                className={`px-2 py-1 text-xs rounded-lg border ${getRoleBadge(admin.role)}`}
                                >
                                {formatRole(admin.role)}
                                </span>

                                {/* LAST SUPER ADMIN BADGE */}
                                {isLastSuperAdmin(admin) && (
                                <span className="text-xs text-yellow-400 border border-yellow-500/30 bg-yellow-500/10 px-2 py-1 rounded-lg">
                                    Last Super Admin
                                </span>
                                )}

                                {/* DROPDOWN */}
                                <select
                                value={admin.role}
                                disabled={
                                    isSelf ||
                                    updatingId === admin.id ||
                                    isLastSuperAdmin(admin)
                                }
                                onChange={(e) =>
                                    handleRoleChange(admin.id, e.target.value)
                                }
                                className="ml-auto rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white disabled:opacity-40"
                                >
                                <option value="viewer">Viewer</option>
                                <option value="operator">Operator</option>
                                <option value="super_admin">Super Admin</option>
                                </select>

                                {/* LOADING */}
                                {updatingId === admin.id && (
                                <span className="text-xs text-slate-400 animate-pulse">
                                    Saving...
                                </span>
                                )}

                                {/* SAVED */}
                                {savedId === admin.id && (
                                <span className="text-xs text-emerald-400">
                                    ✓
                                </span>
                                )}
                            </div>
                            {getAdminRoleHistory(admin.id).length > 0 && (
                                <div className="mt-2 space-y-1 text-xs text-slate-500">
                                    {getAdminRoleHistory(admin.id).map((log, index) => {
                                        const meta = getLogMeta(log);

                                        return (
                                        <div key={`${log.created_at}-${index}`}>
                                            {formatActor(log.actor)} changed{" "}
                                            {formatRole(meta.old_role)} → {formatRole(meta.new_role)}
                                            <span className="text-slate-600">
                                            {" "}· {formatDate(log.created_at)}
                                            </span>
                                        </div>
                                        );
                                    })}
                                </div>
                            )}
                        </td>
                        </tr>
                    );
                    })}

                    {admins.length === 0 && (
                    <tr>
                        <td
                        colSpan={3}
                        className="p-4 text-center text-slate-400"
                        >
                        No admin accounts found.
                        </td>
                    </tr>
                    )}
                </tbody>
                </table>
            </div>
            {/* MOBILE VIEW */}
            <div className="md:hidden space-y-3">
                {visibleAdmins.map((admin) => {
                    const isSelf = currentUser?.id === admin.id;

                    return (
                    <div
                        key={admin.id}
                        className="rounded-xl border border-slate-800 bg-slate-900 p-4 space-y-3"
                    >
                        {/* USERNAME */}
                        <div className="flex justify-between items-center">
                        <div className="text-white font-medium">
                            {admin.username}
                        </div>

                        {/* ROLE BADGE */}
                        <span
                            className={`px-2 py-1 text-xs rounded-lg border ${getRoleBadge(admin.role)}`}
                        >
                            {formatRole(admin.role)}
                        </span>
                        </div>

                        {/* EMAIL */}
                        <div className="text-sm text-slate-400 break-all">
                            {admin.email}
                        </div>

                        {/* LAST SUPER ADMIN */}
                        {isLastSuperAdmin(admin) && (
                        <div className="text-xs text-yellow-400 border border-yellow-500/30 bg-yellow-500/10 px-2 py-1 rounded-lg inline-block">
                            Last Super Admin
                        </div>
                        )}

                        {/* ROLE SELECT */}
                        <div className="flex items-center gap-2">
                        <select
                            value={admin.role}
                            disabled={
                            isSelf ||
                            updatingId === admin.id ||
                            isLastSuperAdmin(admin)
                            }
                            onChange={(e) =>
                            handleRoleChange(admin.id, e.target.value)
                            }
                            className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white disabled:opacity-40"
                        >
                            <option value="viewer">Viewer</option>
                            <option value="operator">Operator</option>
                            <option value="super_admin">Super Admin</option>
                        </select>

                        {getAdminRoleHistory(admin.id).length > 0 && (
                            <div className="space-y-1 border-t border-slate-800 pt-3 text-xs text-slate-500">
                                {getAdminRoleHistory(admin.id).map((log, index) => {
                                const meta = getLogMeta(log);

                                return (
                                    <div key={`${log.created_at}-${index}`}>
                                    {formatActor(log.actor)} changed{" "}
                                    {formatRole(meta.old_role)} → {formatRole(meta.new_role)}
                                    <span className="text-slate-600">
                                        {" "}· {formatDate(log.created_at)}
                                    </span>
                                    </div>
                                );
                                })}
                            </div>
                        )}

                        {updatingId === admin.id && (
                            <span className="text-xs text-slate-400 animate-pulse">
                            Saving...
                            </span>
                        )}

                        {savedId === admin.id && (
                            <span className="text-xs text-emerald-400">
                            ✓
                            </span>
                        )}
                        </div>
                    </div>
                    );
                })}

                {admins.length === 0 && (
                    <div className="text-center text-slate-400 p-4">
                    No admin accounts found.
                    </div>
                )}
            </div>

            <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-sm text-slate-400">
                    Page {page} of {pages}
                </p>

                <div className="flex gap-2">
                    <button
                        onClick={() => setPage((p) => Math.max(1, p - 1))}
                        disabled={page === 1}
                        className="rounded-xl border border-slate-700 px-3 py-2 text-sm text-slate-200 disabled:opacity-40"
                    >
                        Prev
                    </button>

                    <button
                        onClick={() => setPage((p) => Math.min(pages, p + 1))}
                        disabled={page === pages}
                        className="rounded-xl border border-slate-700 px-3 py-2 text-sm text-slate-200 disabled:opacity-40"
                    >
                        Next
                    </button>
                </div>
            </div>
        </div>

        {/* MODAL MUST BE INSIDE SAME ROOT */}
        {confirmOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
            <div className="w-full max-w-md rounded-2xl bg-slate-900 p-6 border border-slate-800">

            <h2 className="text-lg font-semibold text-white">
                Confirm Role Change
            </h2>

            <p className="mt-2 text-sm text-slate-400">
                Change{" "}
                <span className="text-white font-medium">
                {targetAdmin?.username}
                </span>{" "}
                to{" "}
                <span className="text-red-400 font-medium">
                    {formatRole(targetRole)}
                </span>
            </p>

            {targetRole === "super_admin" && (
                <>
                <p className="mt-4 text-sm text-red-400">
                    This grants full system control. Type &quot;PROMOTE&quot; to confirm
                </p>

                <input
                    value={confirmInput}
                    onChange={(e) => setConfirmInput(e.target.value)}
                    placeholder='Type "PROMOTE" to confirm'
                    className="mt-3 w-full rounded-xl border border-slate-700 bg-slate-950 p-3 text-white"
                />
                </>
            )}

            <div className="mt-5 flex justify-end gap-3">
                <button
                onClick={() => setConfirmOpen(false)}
                className="rounded-xl border border-slate-700 px-4 py-2 hover:bg-slate-800 text-white"
                >
                Cancel
                </button>

                <button
                onClick={confirmRoleChange}
                className="rounded-xl bg-red-600 px-4 py-2 text-white hover:bg-red-500"
                >
                Confirm
                </button>
            </div>
            </div>
        </div>
        )}
    </>
  );
}
