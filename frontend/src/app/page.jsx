"use client";

import Image from "next/image";
import Link from "next/link";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Clock3,
  Languages,
  MessageSquare,
  ShieldCheck,
  Siren,
  Sparkles,
  Users,
} from "lucide-react";
import { motion } from "framer-motion";

import AppShell from "@/components/layout/AppShell";
import PublicHeader from "@/components/layout/PublicHeader";

const stats = [
  { label: "Target activation", value: "< 2 min" },
  { label: "Supported languages", value: "Vietnamese · Chinese · Korean" },
  { label: "Channels", value: "Email · SMS · Telegram" },
];

const features = [
  {
    icon: Siren,
    title: "AI emergency drafting",
    description:
      "Turn raw incident details into calm, structured alerts with severity-aware wording.",
  },
  {
    icon: Languages,
    title: "Translation workflow",
    description:
      "Prepare translated versions for multilingual school communities before dispatch.",
  },
  {
    icon: MessageSquare,
    title: "Multi-channel dispatch",
    description:
      "Coordinate consistent communication across email, SMS, and Telegram.",
  },
  {
    icon: ShieldCheck,
    title: "Audit-ready operations",
    description:
      "Track workflow history, delivery events, and operational logs for review.",
  },
];

const workflowSteps = [
  "Describe incident",
  "Generate AI draft",
  "Review translations",
  "Choose channels",
  "Send and monitor",
];

function ImageCard({ src, alt, eyebrow, title, description, className = "" }) {
  return (
    <div
      className={`group relative overflow-hidden rounded-3xl border border-slate-800 bg-slate-900 shadow-2xl shadow-black/30 min-h-105 transition hover:-translate-y-1 ${className}`}
    >
      <Image
        src={src}
        alt={alt}
        fill
        sizes="(min-width: 1024px) 50vw, 100vw"
        className="absolute inset-0 h-full w-full object-cover brightness-90 contrast-110 transition duration-700 group-hover:scale-110"
      />

      <div className="absolute inset-0 bg-linear-to-t from-slate-950 via-slate-950/30 to-transparent" />

      <div className="absolute inset-x-0 bottom-0 p-5 sm:p-6">
        <p className="text-xs font-semibold uppercase tracking-wide text-red-300">
          {eyebrow}
        </p>

        <h3 className="mt-2 text-xl font-black bg-linear-to-r from-white to-slate-400 bg-clip-text text-transparent">
          {title}
        </h3>

        <p className="mt-2 max-w-md text-sm leading-6 text-slate-300">
          {description}
        </p>
      </div>
    </div>
  );
}

export default function IntroPage() {
  return (
    <AppShell showHeader={false}>
      <div className="relative overflow-hidden bg-slate-950 text-slate-100">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_0%,rgba(239,68,68,0.25),transparent_32%),radial-gradient(circle_at_80%_12%,rgba(148,163,184,0.15),transparent_30%)]" />

        <PublicHeader active="home" />

        <main className="relative">
          <motion.section
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mx-auto grid max-w-7xl gap-10 px-4 py-14 sm:py-18 lg:grid-cols-[1.05fr_0.95fr] lg:items-center lg:py-24"
          >
            <div>
              <div className="inline-flex items-center gap-2 rounded-full border border-red-900/70 bg-red-950/40 shadow-lg shadow-red-950/30 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-red-200">
                <AlertTriangle size={14} />
                AI-powered school emergency communication
              </div>

              <h2 className="mt-6 max-w-4xl text-4xl font-black tracking-tight text-white sm:text-5xl lg:text-6xl">
                Faster, clearer emergency messages for schools.
              </h2>

              <p className="mt-5 max-w-2xl text-base leading-8 text-slate-300 sm:text-lg">
                Flare helps school teams create, review, and deliver emergency
                messages through one structured workflow, keeping communication
                clear when every minute matters.
              </p>

              <p className="mt-3 text-sm text-slate-400">
                Designed for school administrators, operators, and teachers.
              </p>

              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <Link
                  href="/signup"
                  className="inline-flex items-center justify-center gap-2 rounded-2xl bg-red-600 px-5 py-3 text-sm font-bold text-white shadow-xl shadow-red-950/30 transition hover:-translate-y-1 hover:shadow-xl hover:bg-red-500"
                >
                  Create Account
                  <ArrowRight size={17} />
                </Link>

                <Link
                  href="/login"
                  className="inline-flex items-center justify-center rounded-2xl border border-slate-700 bg-slate-900/60 px-5 py-3 text-sm font-bold text-slate-200 transition hover:-translate-y-1 hover:shadow-xl hover:shadow-red-950/30 hover:bg-slate-900 hover:text-white"
                >
                  Login to Flare
                </Link>
              </div>

              <div className="mt-8 grid gap-3 sm:grid-cols-3">
                {stats.map((stat) => (
                  <div
                    key={stat.label}
                    className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4 shadow-xl shadow-black/10"
                  >
                    <p className="text-xs uppercase tracking-wide text-slate-500">
                      {stat.label}
                    </p>

                    <p className="mt-1 text-lg font-black text-white">
                      {stat.value}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <ImageCard
              src="/images/hero.png"
              alt="Emergency communication interface"
              priority
              eyebrow="Command workflow"
              title="Draft, review, and send from one place"
              description="Coordinate emergency messaging with clarity and control."
              className="min-h-115"
            />
          </motion.section>

          <motion.section
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mx-auto max-w-7xl px-4 py-8 sm:py-12"
          >
            <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-red-400">
                  Core capabilities
                </p>

                <h2 className="mt-2 text-2xl font-black text-white sm:text-3xl">
                  Built for high-pressure communication workflows.
                </h2>
              </div>

              <p className="max-w-xl text-sm leading-6 text-slate-400">
                Flare focuses on what matters most during an emergency:
                message quality, review, delivery, and traceability.
              </p>
            </div>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              {features.map((feature, i) => {
                const Icon = feature.icon;

                return (
                  <motion.div
                    key={feature.title}
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.1 }}
                    viewport={{ once: true }}
                    className="group rounded-3xl border border-slate-800 bg-slate-900/90 p-5 shadow-xl shadow-black/10 transition hover:-translate-y-1 hover:border-red-900/70 hover:bg-slate-900"
                  >
                    <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-red-950 text-red-300 transition group-hover:scale-110 group-hover:bg-red-900">
                      <Icon size={22} />
                    </div>

                    <h3 className="font-bold text-white">
                      {feature.title}
                    </h3>

                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      {feature.description}
                    </p>
                  </motion.div>
                );
              })}
            </div>
          </motion.section>
          
          <motion.section
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mx-auto grid max-w-7xl gap-6 px-4 py-10 lg:grid-cols-[0.9fr_1.1fr] lg:items-stretch"
          >
            <ImageCard
              src="/images/monitor.png"
              alt="School emergency operations"
              eyebrow="Visibility"
              title="Monitor communication after sending"
              description="Track communication outcomes across all channels."
            />

            <div className="rounded-3xl border border-slate-800 bg-slate-900/90 p-6 shadow-xl shadow-black/10 sm:p-8">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-red-950 text-red-300">
                <Sparkles size={22} />
              </div>

              <p className="mt-5 text-xs font-semibold uppercase tracking-wide text-red-400">
                Controlled workflow
              </p>

              <h2 className="mt-3 text-3xl font-black tracking-tight bg-linear-to-r from-white to-slate-400 bg-clip-text text-transparent">
                Review-first communication, not one-click chaos.
              </h2>

              <p className="mt-3 text-sm leading-7 text-slate-400">
                Flare keeps the process structured: describe the incident,
                review AI-generated content, verify translations, choose
                channels, and monitor the send result without jumping between
                tools.
              </p>

              <div className="mt-6 space-y-3">
                {workflowSteps.map((step, index) => (
                  <div
                    key={step}
                    className="flex items-center gap-3 rounded-2xl border border-slate-800 bg-slate-950 p-4 transition hover:border-slate-700"
                  >
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-red-600 text-sm font-black text-white">
                      {index + 1}
                    </div>

                    <p className="font-semibold text-slate-100">
                      {step}
                    </p>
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
            className="mx-auto max-w-7xl px-4 py-10 sm:py-14"
          >
            <div className="grid gap-4 rounded-3xl border border-slate-800 bg-slate-900/90 p-5 shadow-xl shadow-black/10 sm:p-6 md:grid-cols-3">
              <div className="flex gap-3">
                <Clock3 className="mt-1 shrink-0 text-red-300" size={22} />

                <div>
                  <h3 className="font-bold text-white">
                    Reduce response time
                  </h3>

                  <p className="mt-1 text-sm leading-6 text-slate-400">
                    Move from scattered manual drafting to one guided alert
                    workflow.
                  </p>
                </div>
              </div>

              <div className="flex gap-3">
                <Users className="mt-1 shrink-0 text-red-300" size={22} />

                <div>
                  <h3 className="font-bold text-white">
                    Support school teams
                  </h3>

                  <p className="mt-1 text-sm leading-6 text-slate-400">
                    Give administrators, operators, and teachers role-aware
                    access to the right information.
                  </p>
                </div>
              </div>

              <div className="flex gap-3">
                <Activity className="mt-1 shrink-0 text-red-300" size={22} />

                <div>
                  <h3 className="font-bold text-white">
                    Monitor what happened
                  </h3>

                  <p className="mt-1 text-sm leading-6 text-slate-400">
                    Use history, audit logs, and operational metrics for review.
                  </p>
                </div>
              </div>
            </div>
          </motion.section>

          <motion.section
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
            className="mx-auto max-w-7xl px-4 pb-16 pt-4"
          >
            <div className="relative overflow-hidden rounded-3xl border border-red-900/60 bg-red-950/30 p-6 text-center shadow-2xl shadow-red-950/20 sm:p-8">
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_0%,rgba(239,68,68,0.25),transparent_32%),radial-gradient(circle_at_80%_12%,rgba(148,163,184,0.15),transparent_30%)]" />

              <div className="relative">
                <CheckCircle2 className="mx-auto text-red-300" size={34} />

                <h2 className="mt-4 text-2xl font-black text-white sm:text-3xl">
                  Be ready before the next emergency happens.
                </h2>

                <p className="mx-auto mt-3 max-w-2xl text-sm leading-7 text-red-100/80">
                  Create an account or log in to start drafting emergency
                  messages, reviewing translations, and managing dispatch
                  workflows.
                </p>

                <div className="mt-6 flex flex-col justify-center gap-3 sm:flex-row">
                  <Link
                    href="/signup"
                    className="rounded-2xl bg-red-600 px-5 py-3 text-sm font-bold text-white transition hover:bg-red-500"
                  >
                    Sign Up
                  </Link>

                  <Link
                    href="/login"
                    className="rounded-2xl border border-red-800 px-5 py-3 text-sm font-bold text-red-100 transition hover:bg-red-900/50"
                  >
                    Login
                  </Link>
                </div>
              </div>
            </div>
          </motion.section>
        </main>
      </div>
    </AppShell>
  );
}
