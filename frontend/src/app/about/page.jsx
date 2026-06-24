"use client";

import { useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  ArrowRight,
  CheckCircle2,
  Eye,
  MessagesSquare,
  ShieldCheck,
  Users,
} from "lucide-react";

import AppShell from "@/components/layout/AppShell";
import PublicHeader from "@/components/layout/PublicHeader";
import { getCurrentUser } from "@/lib/auth";

const principles = [
  {
    icon: Eye,
    title: "Human review first",
    description:
      "Flare supports fast drafting, but keeps people responsible for final message approval.",
  },
  {
    icon: ShieldCheck,
    title: "Structured and traceable",
    description:
      "Workflows are designed around consistency, audit history, and operational clarity.",
  },
  {
    icon: MessagesSquare,
    title: "One message, many channels",
    description:
      "The system helps teams keep emergency communication consistent across supported channels.",
  },
];

export default function AboutPage() {
  const router = useRouter();

  useEffect(() => {
    const user = getCurrentUser();

    if (user) {
      router.replace(
        user.role === "viewer"
          ? "/history"
          : "/dashboard"
      );
    }
  }, [router]);

  return (
    <AppShell showHeader={false}>
      <div className="relative overflow-hidden bg-slate-950 text-slate-100">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_0%,rgba(239,68,68,0.22),transparent_32%),radial-gradient(circle_at_80%_12%,rgba(148,163,184,0.12),transparent_30%)]" />

        <PublicHeader active="about" />

        <main className="relative">
          <motion.section
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="mx-auto grid max-w-7xl gap-8 px-4 py-14 sm:py-16 lg:grid-cols-[1fr_0.85fr] lg:items-center lg:py-20"
          >
            <div>
              <p className="inline-flex rounded-full border border-red-900/70 bg-red-950/40 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-red-200 shadow-lg shadow-red-950/30">
                About Flare
              </p>

              <h1 className="mt-6 max-w-4xl text-4xl font-black tracking-tight text-white sm:text-5xl lg:text-6xl">
                Built to make emergency communication clearer under pressure.
              </h1>

              <p className="mt-5 max-w-2xl text-base leading-8 text-slate-300 sm:text-lg">
                Flare is an AI-assisted emergency communication system for
                schools. It helps teams create, review, translate, dispatch,
                and monitor urgent messages through one structured workflow.
              </p>
            </div>

            <div className="rounded-3xl border border-slate-800 bg-slate-900/90 p-6 shadow-2xl shadow-black/20 sm:p-8">
              <Users className="text-red-300" size={32} />

              <h2 className="mt-4 text-2xl font-black text-white">
                Designed for school teams
              </h2>

              <p className="mt-3 text-sm leading-7 text-slate-400">
                Flare is intended for school administrators, operators, and
                teachers who need fast access to reliable emergency messaging
                workflows.
              </p>

              <div className="mt-5 space-y-3">
                {[
                  "School administrators",
                  "System operators",
                  "Teachers and staff viewers",
                ].map((item) => (
                  <div
                    key={item}
                    className="flex items-center gap-3 rounded-2xl border border-slate-800 bg-slate-950 p-3"
                  >
                    <CheckCircle2 className="shrink-0 text-red-300" size={18} />
                    <span className="text-sm font-semibold text-slate-200">
                      {item}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </motion.section>

          <motion.section
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mx-auto max-w-7xl px-4 py-8 sm:py-12"
          >
            <div className="rounded-3xl border border-slate-800 bg-slate-900/90 p-6 shadow-xl shadow-black/10 sm:p-8">
              <p className="text-xs font-semibold uppercase tracking-wide text-red-400">
                Why it exists
              </p>

              <h2 className="mt-3 text-3xl font-black text-white">
                School emergency communication is often too fragmented.
              </h2>

              <div className="mt-5 grid gap-5 text-sm leading-7 text-slate-400 md:grid-cols-2">
                <p>
                  During emergencies, school teams can lose time switching
                  between tools, rewriting the same message, checking
                  translations, and confirming whether communication was sent.
                </p>

                <p>
                  Flare exists to reduce that coordination burden by giving
                  teams a single, review-first workflow for creating and
                  managing emergency messages.
                </p>
              </div>
            </div>
          </motion.section>

          <motion.section
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mx-auto max-w-7xl px-4 py-8 sm:py-12"
          >
            <div className="mb-6">
              <p className="text-xs font-semibold uppercase tracking-wide text-red-400">
                Design principles
              </p>

              <h2 className="mt-2 text-2xl font-black text-white sm:text-3xl">
                Fast does not mean uncontrolled.
              </h2>
            </div>

            <div className="grid gap-4 md:grid-cols-3">
              {principles.map((item, index) => {
                const Icon = item.icon;

                return (
                  <motion.div
                    key={item.title}
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    transition={{ delay: index * 0.1 }}
                    className="rounded-3xl border border-slate-800 bg-slate-900/90 p-5 shadow-xl shadow-black/10"
                  >
                    <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-red-950 text-red-300">
                      <Icon size={22} />
                    </div>

                    <h3 className="font-bold text-white">
                      {item.title}
                    </h3>

                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      {item.description}
                    </p>
                  </motion.div>
                );
              })}
            </div>
          </motion.section>

          <motion.section
            initial={{ opacity: 0, scale: 0.96 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
            className="mx-auto max-w-7xl px-4 pb-16 pt-8"
          >
            <div className="rounded-3xl border border-red-900/60 bg-red-950/30 p-6 text-center shadow-2xl shadow-red-950/20 sm:p-8">
              <h2 className="text-2xl font-black text-white sm:text-3xl">
                Explore the product from the landing page.
              </h2>

              <p className="mx-auto mt-3 max-w-2xl text-sm leading-7 text-red-100/80">
                Return home to review Flare’s main workflow, supported
                capabilities, and sign-in options.
              </p>

              <Link
                href="/"
                className="mt-6 inline-flex items-center justify-center gap-2 rounded-2xl bg-red-600 px-5 py-3 text-sm font-bold text-white transition hover:bg-red-500"
              >
                Back to Home
                <ArrowRight size={17} />
              </Link>
            </div>
          </motion.section>
        </main>
      </div>
    </AppShell>
  );
}
