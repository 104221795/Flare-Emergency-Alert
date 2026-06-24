"use client";

import Link from "next/link";
import { useState } from "react";
import { Menu } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export default function PublicHeader({ active = "home" }) {
  const [menuOpen, setMenuOpen] = useState(false);

  function linkClass(key) {
    const isActive = active === key;

    return isActive
      ? "rounded-xl bg-red-600 px-3 py-2 text-xs font-semibold text-white shadow-lg shadow-red-950/30 transition hover:bg-red-500 sm:px-4 sm:text-sm"
      : "rounded-xl border border-slate-700 px-3 py-2 text-xs font-semibold text-slate-200 transition hover:bg-slate-800 hover:text-white sm:px-4 sm:text-sm";
  }

  return (
    <>
      <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-900/80 px-4 py-4 backdrop-blur-2xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4">
          <Link href="/" className="flex shrink-0 items-center gap-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/images/flare_logo.png"
              alt="Flare logo"
              className="h-10 w-10 rounded-xl object-cover"
            />

            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-red-400">
                Emergency Communication System
              </p>

              <h1 className="text-xl font-bold text-white">
                Flare
              </h1>
            </div>
          </Link>

          {/* MOBILE BUTTON */}
          <button
            onClick={() => setMenuOpen(true)}
            className="rounded-xl border border-slate-700 px-3 py-2 min-[705px]:hidden"
            aria-label="Open menu"
          >
            <Menu size={18} />
          </button>

          {/* DESKTOP NAV */}
          <nav className="hidden min-[705px]:flex items-center gap-2">
            <Link href="/" className={linkClass("home")}>
              Home
            </Link>

            <Link href="/about" className={linkClass("about")}>
              About
            </Link>

            <Link href="/login" className={linkClass("login")}>
              Login
            </Link>

            <Link href="/signup" className={linkClass("signup")}>
              Sign Up
            </Link>
          </nav>
        </div>
      </header>

      <AnimatePresence>
        {menuOpen && (
          <div className="fixed inset-0 z-[9999]">
            <motion.div
              className="absolute inset-0 bg-black/60"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMenuOpen(false)}
            />

            <motion.div
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              transition={{
                type: "spring",
                stiffness: 260,
                damping: 25,
              }}
              className="absolute right-0 top-0 z-[10000] h-full w-72 bg-slate-950 border-l border-slate-800 shadow-2xl flex flex-col"
            >
              <h2 className="text-lg font-semibold px-4 py-4 border-b border-slate-800">
                Menu
              </h2>

              <div className="flex flex-col gap-6 p-4">
                <div className="flex flex-col gap-2">
                  <p className="text-xs text-slate-500 uppercase">
                    Navigation
                  </p>

                  <Link
                    href="/"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 transition"
                  >
                    Home
                  </Link>

                  <Link
                    href="/about"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 transition"
                  >
                    About
                  </Link>

                  <Link
                    href="/login"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-xl border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800 transition"
                  >
                    Login
                  </Link>

                  <Link
                    href="/signup"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-xl bg-red-950 px-4 py-2 text-sm text-red-300 hover:bg-red-900 transition"
                  >
                    Sign Up
                  </Link>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
}
