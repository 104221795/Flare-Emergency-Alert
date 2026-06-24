"use client";

import { motion, AnimatePresence, useReducedMotion } from "framer-motion";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { usePathname } from "next/navigation";

import Navigation from "@/components/Navigation";
import { api } from "@/lib/api";
import {
  clearCurrentUser,
  getCurrentUser,
  isOperatorOrAdmin,
} from "@/lib/auth";
import UserGuideModal from "./UserGuideModal";
import { Menu, PanelLeft } from "lucide-react";

/**
 * AppHeader Component
 * The global top navigation bar. Handles user session display, 
 * navigation links, and the logout flow.
 */
export default function AppHeader({ onOpenSidebar }) {
  const router = useRouter();

  const pathname = usePathname();

  // --- State Management ---
  const [user, setUser] = useState(null);                // Stores authenticated user details
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    setUser(getCurrentUser());
    setHydrated(true);
  }, []);
  const [showGuide, setShowGuide] = useState(false);     // Controls the User Guide modal visibility
  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false); // Controls the logout confirmation overlay
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const shouldReduceMotion = useReducedMotion();

  /**
   * Handles the logout process:
   * 1. Attempts to invalidate the session on the server
   * 2. Clears local auth data regardless of server success
   * 3. Redirects user to login page
   */
  async function logout() {
    try {
      await api.logout();
    } catch (err) {
      // We catch and ignore errors here so the user is still logged out 
      // locally even if the network request fails.
      console.error("Logout request failed", err);
    }

    clearCurrentUser();
    router.replace("/");
  }

  function formatRole(role) {
    if (!role) return "Viewer";

    return role
      .split("_")
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");
  }

  const canShowGuide = hydrated && isOperatorOrAdmin(user);

  return (
    <>
      <header className="border-b border-slate-800 bg-slate-900/80 px-4 py-4 w-full">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4">
          
          {/* Branding Section */}
          <div className="shrink-0">
            <p className="text-xs font-semibold uppercase tracking-wide text-red-400">
              Emergency Communication System
            </p>
            <h1 className="text-xl font-bold">Flare</h1>
          </div>

          <div className="flex min-w-0 flex-1 items-center justify-end">
  
            {/* Mobile menu button */}
            <div className="ml-auto flex gap-2 min-[1103px]:hidden">
              {/* Sidebar button */}
              {onOpenSidebar && pathname !== "/monitor" && pathname !== "/history" && (
                <button
                  type="button"
                  aria-label="Open workflow sidebar"
                  onClick={() => onOpenSidebar?.()}
                  className="rounded-xl border border-slate-700 px-3 py-2 text-sm"
                >
                  <PanelLeft size={18} />
                </button>
              )}

              {/* Navigation menu */}
              <button
                type="button"
                aria-label="Open navigation menu"
                onClick={() => setMobileMenuOpen(true)}
                className="rounded-xl border border-slate-700 px-3 py-2 text-sm"
              >
                <Menu size={18} />
              </button>
            </div>

            {/* Desktop actions */}
            <div className="hidden min-[1103px]:flex items-center justify-end gap-1.5 md:gap-2">
              <Navigation />

              {/* Auth-dependent Actions: Only shown if a user is logged in */}
              {user && (
                <>
                  {canShowGuide && (
                    <button
                      onClick={() => setShowGuide(true)}
                      className="rounded-xl border border-slate-700 px-4 py-2 text-sm font-medium text-slate-300 transition hover:bg-slate-800 hover:text-white cursor-pointer hidden sm:block"
                    >
                      User Guide
                    </button>
                  )}

                  <button
                    onClick={() => setShowLogoutConfirm(true)}
                    className="rounded-xl bg-red-950 px-4 py-2 text-sm font-medium text-red-300 transition hover:bg-red-900 cursor-pointer hidden sm:block"
                  >
                    Logout
                  </button>

                  <div className="hidden md:flex items-center gap-2 px-2">
                    <span className="text-xs text-slate-400 whitespace-nowrap">
                      {user.username} ({formatRole(user.role)})
                    </span>

                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src="/images/pfp.png"
                      alt="Profile"
                      className="h-7 w-7 rounded-full border border-slate-700"
                    />
                  </div>
                </>
                
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Instructional Modal */}
      <UserGuideModal
        open={showGuide}
        onClose={() => setShowGuide(false)}
      />

      <AnimatePresence>
        {mobileMenuOpen && (
          <div
            className="fixed inset-0 z-50"
            role="dialog"
            aria-modal="true"
            aria-labelledby="mobile-menu-title"
          >

            <motion.div
              className="absolute inset-0 bg-black/60"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileMenuOpen(false)}
            />

            <motion.div
              initial={shouldReduceMotion ? false : { x: "100%" }}
              animate={{ x: 0 }}
              exit={shouldReduceMotion ? { opacity: 0 } : { x: "100%" }}
              transition={{
                type: shouldReduceMotion ? "tween" : "spring",
                stiffness: 260,
                damping: 25,
                duration: shouldReduceMotion ? 0.01 : undefined,
              }}
              className="absolute right-0 top-0 h-full w-72 bg-slate-950 border-l border-slate-800 shadow-2xl flex flex-col"
            >
              <h2 id="mobile-menu-title" className="text-lg font-semibold px-4 py-4 border-b border-slate-800">
                Menu
              </h2>

              <div className="flex flex-col gap-6 p-4">

                {/* Navigation */}
                <div className="flex flex-col gap-2">
                  <p className="text-xs text-slate-500 uppercase">Navigation</p>
                  <Navigation variant="vertical" />
                </div>

                {user && (
                  <>
                    {/* Help */}
                    {canShowGuide && (
                      <div className="flex flex-col gap-2">
                        <p className="text-xs text-slate-500 uppercase">Help</p>

                        <button
                          onClick={() => {
                            setShowGuide(true);
                            setMobileMenuOpen(false);
                          }}
                          className="rounded-xl border border-slate-700 px-4 py-2 text-sm text-left hover:bg-slate-800 transition"
                        >
                          User Guide
                        </button>
                      </div>
                    )}

                    {/* Account */}
                    <div className="flex flex-col gap-2">
                      <p className="text-xs text-slate-500 uppercase">Account</p>

                      <button
                        onClick={() => {
                          setShowLogoutConfirm(true);
                          setMobileMenuOpen(false);
                        }}
                        className="rounded-xl bg-red-950 px-4 py-2 text-sm text-left text-red-300 hover:bg-red-900 transition"
                      >
                        Logout
                      </button>
                    </div>
                  </>
                )}
              </div>

              {user && (
                <div className="mt-auto border-t border-slate-800 px-4 py-4">
                  <div className="flex items-center justify-end gap-2">
  
                    <p className="text-sm text-slate-300 truncate max-w-35 text-right">
                      {user.username} ({formatRole(user.role)})
                    </p>

                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src="/images/pfp.png"
                      alt="Profile"
                      className="h-8 w-8 rounded-full border border-slate-700 shrink-0"
                    />
                  </div>
                </div>
              )}
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* Manual Logout Confirmation Overlay */}
      {showLogoutConfirm && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="logout-confirm-title"
          aria-describedby="logout-confirm-description"
        >
          <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl">
            <h2 id="logout-confirm-title" className="text-lg font-semibold">Confirm Logout</h2>

            <p id="logout-confirm-description" className="mt-2 text-sm text-slate-400">
              Are you sure you want to log out of Flare?
            </p>

            <div className="mt-6 flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setShowLogoutConfirm(false)}
                className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 cursor-pointer"
              >
                Cancel
              </button>

              <button
                type="button"
                onClick={logout}
                className="rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold hover:bg-red-500 cursor-pointer"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
