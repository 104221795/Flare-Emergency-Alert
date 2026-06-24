"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Eye, EyeOff, Wand2 } from "lucide-react";
import { motion } from "framer-motion";
import { api } from "@/lib/api";
import {
  normalizeAuthResponse,
  setCurrentUser,
} from "@/lib/auth";
import AppShell from "@/components/layout/AppShell";
import PublicHeader from "@/components/layout/PublicHeader";

const FormMotionContainer =
  process.env.NODE_ENV === "test" ? "div" : motion.div;

const formMotionProps =
  process.env.NODE_ENV === "test"
    ? {}
    : {
        initial: { opacity: 0, y: 30 },
        animate: { opacity: 1, y: 0 },
        transition: { duration: 0.6 },
      };

export default function SignupPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    confirm_password: "",
  });

  const [showPassword, setShowPassword] =
    useState(false);

  const [capsLock, setCapsLock] =
    useState(false);

  const [error, setError] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  function updateField(key, value) {
    setForm((prev) => ({
      ...prev,
      [key]: value,
    }));
  }

  function generatePassword() {
    const upper = "ABCDEFGHJKLMNPQRSTUVWXYZ";
    const lower = "abcdefghijkmnopqrstuvwxyz";
    const nums = "23456789";
    const special = "!@#$%^&*";
    const all = upper + lower + nums + special;

    let chars = [
      upper[Math.floor(Math.random() * upper.length)],
      lower[Math.floor(Math.random() * lower.length)],
      nums[Math.floor(Math.random() * nums.length)],
      special[Math.floor(Math.random() * special.length)],
    ];

    while (chars.length < 14) {
      chars.push(
        all[Math.floor(Math.random() * all.length)]
      );
    }

    chars = chars.sort(() => Math.random() - 0.5);

    const pass = chars.join("");

    setForm((prev) => ({
      ...prev,
      password: pass,
      confirm_password: pass,
    }));
  }

  const checks = {
    username:
      form.username.trim().length >= 3,

    email:
      /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(
        form.email
      ),

    length:
      form.password.length >= 10,

    upper:
      /[A-Z]/.test(form.password),

    lower:
      /[a-z]/.test(form.password),

    number:
      /\d/.test(form.password),

    special:
      /[^\w\s]/.test(form.password),

    match:
      form.password &&
      form.password ===
        form.confirm_password,
  };

  const score =
    [
      checks.length,
      checks.upper,
      checks.lower,
      checks.number,
      checks.special,
      checks.match,
    ].filter(Boolean).length;

  const formValid =
    checks.username &&
    checks.email &&
    score === 6;

  async function handleSubmit(e) {
    e.preventDefault();

    if (!formValid) return;

    setError("");

    try {
      setLoading(true);

      await api.signup(form);

      const res =
        await api.login({
          username:
            form.username,
          password:
            form.password,
        });

      const authUser = normalizeAuthResponse(res);

      if (!authUser?.access_token) {
        throw new Error("Login response missing access token.");
      }

      setCurrentUser(authUser);

      router.replace(
        authUser.role === "viewer"
          ? "/history"
          : "/dashboard"
      );
    } catch (err) {
      setError(
        err.message ||
          "Signup failed"
      );
    } finally {
      setLoading(false);
    }
  }

  function rule(ok, text) {
    return (
      <li
        className={`text-sm ${
          ok
            ? "text-emerald-400"
            : "text-slate-500"
        }`}
      >
        {ok ? "✓" : "•"} {text}
      </li>
    );
  }

  function barColor() {
    if (score <= 2)
      return "bg-red-500";
    if (score <= 4)
      return "bg-yellow-500";
    return "bg-emerald-500";
  }

  return (
    <AppShell showHeader={false}>
      <div className="relative overflow-hidden bg-slate-950 text-slate-100">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_0%,rgba(239,68,68,0.25),transparent_32%),radial-gradient(circle_at_80%_12%,rgba(148,163,184,0.15),transparent_30%)]" />
          <PublicHeader active="signup" />

          <FormMotionContainer
            {...formMotionProps}
            className="flex flex-1 items-center justify-center px-4 py-8 sm:p-8"
          >
            <form
              onSubmit={handleSubmit}
              className="w-full max-w-md rounded-3xl border border-slate-800 bg-slate-900/90 backdrop-blur-sm p-6 shadow-2xl shadow-black/20 sm:p-8"
            >
              <p className="text-xs font-semibold uppercase tracking-wide text-red-400">
                Emergency Communication System
              </p>

              <h1 className="mt-2 text-2xl sm:text-3xl font-bold text-white">
                Create A Flare Account
              </h1>

              <p className="mt-2 text-sm text-slate-400">
                Register an admin account
                to use Flare.
              </p>

              {error && (
                <div className="mt-4 rounded-xl border border-red-900 bg-red-950/50 p-3 text-sm text-red-200">
                  {error}
                </div>
              )}

              <label className="mt-6 block text-sm font-medium text-slate-200">
                Username
              </label>

              <input
                value={form.username}
                onChange={(e) =>
                  updateField(
                    "username",
                    e.target.value
                  )
                }
                className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 p-3"
              />

              <label className="mt-4 block text-sm font-medium text-slate-200">
                Email
              </label>

              <input
                value={form.email}
                onChange={(e) =>
                  updateField(
                    "email",
                    e.target.value
                  )
                }
                className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 p-3"
              />

              <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
                <label className="text-sm font-medium text-slate-200">
                  Password
                </label>

                <button
                  type="button"
                  onClick={
                    generatePassword
                  }
                  className="flex items-center gap-1 text-xs text-red-400 hover:text-red-300"
                >
                  <Wand2 size={14} />
                  Generate
                </button>
              </div>

              <div className="mt-2 flex items-center gap-2">
                <input
                  type={
                    showPassword
                      ? "text"
                      : "password"
                  }
                  value={form.password}
                  onChange={(e) =>
                    updateField(
                      "password",
                      e.target.value
                    )
                  }
                  onKeyUp={(e) =>
                    setCapsLock(
                      e.getModifierState(
                        "CapsLock"
                      )
                    )
                  }
                  className="w-full rounded-xl border border-slate-700 bg-slate-950 p-3"
                />

                <button
                  type="button"
                  onClick={() =>
                    setShowPassword(
                      !showPassword
                    )
                  }
                  className="rounded-xl border border-slate-700 px-3 py-2 hover:bg-slate-800 shrink-0"
                >
                  {showPassword ? (
                    <EyeOff
                      size={18}
                    />
                  ) : (
                    <Eye size={18} />
                  )}
                </button>
              </div>

              {capsLock && (
                <p className="mt-2 text-xs text-yellow-400">
                  Caps Lock is ON
                </p>
              )}

              <label className="mt-4 block text-sm font-medium text-slate-200">
                Confirm Password
              </label>

              <input
                type={
                  showPassword
                    ? "text"
                    : "password"
                }
                value={
                  form.confirm_password
                }
                onChange={(e) =>
                  updateField(
                    "confirm_password",
                    e.target.value
                  )
                }
                className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 p-3"
              />

              <ul className="mt-4 space-y-1 text-xs sm:text-sm">
                {rule(
                  checks.length,
                  "10+ characters"
                )}
                {rule(
                  checks.upper,
                  "Uppercase"
                )}
                {rule(
                  checks.lower,
                  "Lowercase"
                )}
                {rule(
                  checks.number,
                  "Number"
                )}
                {rule(
                  checks.special,
                  "Special character"
                )}
                {rule(
                  checks.match,
                  "Passwords match"
                )}
              </ul>

              <div className="mt-3 h-2 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className={`h-2 transition-all ${barColor()}`}
                  style={{
                    width: `${
                      (score / 6) *
                      100
                    }%`,
                  }}
                />
              </div>

              <button
                disabled={
                  !formValid ||
                  loading
                }
                className="mt-6 w-full rounded-xl bg-red-600 p-3 font-semibold text-white hover:bg-red-500 disabled:cursor-not-allowed disabled:opacity-40"
              >
                {loading
                  ? "Creating account..."
                  : "Sign Up"}
              </button>

              <p className="mt-4 text-center text-sm text-slate-400">
                Already have an
                account?{" "}
                <Link
                  href="/login"
                  className="text-red-400 hover:text-red-300"
                >
                  Login
                </Link>
              </p>
            </form>
          </FormMotionContainer>
      </div>
    </AppShell>
  );
}