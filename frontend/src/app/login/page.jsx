"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Eye, EyeOff } from "lucide-react";
import { motion } from "framer-motion";
import { api } from "@/lib/api";
import { setCurrentUser, normalizeAuthResponse } from "@/lib/auth";
import AppShell from "@/components/layout/AppShell";
import PublicHeader from "@/components/layout/PublicHeader";
import { GoogleLogin } from "@react-oauth/google";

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

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [remember, setRemember] = useState(true);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [showForgot, setShowForgot] = useState(false);
  const [emailReset, setEmailReset] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [resetPassword, setResetPassword] = useState("");
  const [resetConfirmPassword, setResetConfirmPassword] = useState("");
  const [resetMessage, setResetMessage] = useState("");
  const [resetError, setResetError] = useState("");
  const [resetLoading, setResetLoading] = useState(false);
  const [resetMode, setResetMode] = useState("request");
  const googleButtonRef = useRef(null);
  const [googleButtonWidth, setGoogleButtonWidth] = useState(320);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const token = params.get("reset_token");

    if (token) {
      window.history.replaceState({}, "", "/login");

      queueMicrotask(() => {
        setResetToken(token);
        setResetMode("confirm");
        setShowForgot(true);
      });
    }
  }, []);

  useEffect(() => {
    if (!googleButtonRef.current) return;

    const updateWidth = () => {
      const width = googleButtonRef.current?.offsetWidth || 320;
      setGoogleButtonWidth(Math.max(240, Math.min(width, 400)));
    };

    updateWidth();

    if (typeof ResizeObserver === "undefined") {
      return;
    }

    const observer = new ResizeObserver(updateWidth);
    observer.observe(googleButtonRef.current);

    return () => observer.disconnect();
  }, []);

  async function handleGoogleLoginSuccess(response) {
    try {
      setLoading(true);

      const credential = response?.credential;
      if (!credential) {
        console.error("Google login response missing credential", response);
        throw new Error("Google login did not return a credential token.");
      }

      const res = await api.googleLogin({ credential });

      const authUser = normalizeAuthResponse(res);

      if (!authUser?.access_token) {
        throw new Error("Login response missing access token.");
      }

      setCurrentUser(authUser, remember);

      router.replace(
        authUser.role === "viewer"
          ? "/history"
          : "/dashboard"
      );
    } catch (err) {
      setError(err.message || "Google login failed");
    } finally {
      setLoading(false);
    }
  }

  const handleForgotPassword = async () => {
    setResetError("");
    setResetMessage("");

    if (!emailReset.includes("@")) {
      setResetError("Enter a valid email address.");
      return;
    }

    try {
      setResetLoading(true);
      const res = await api.requestPasswordReset({ email: emailReset });
      setResetMessage(
        res?.message ||
          "If an account exists for that email, a reset link has been sent."
      );
    } catch (err) {
      setResetError(err.message || "Failed to send reset email.");
    } finally {
      setResetLoading(false);
    }
  };

  const handleConfirmPasswordReset = async () => {
    setResetError("");
    setResetMessage("");

    if (!resetToken.trim()) {
      setResetError("Open the reset link from your email before setting a new password.");
      return;
    }

    if (resetPassword !== resetConfirmPassword) {
      setResetError("Passwords do not match.");
      return;
    }

    try {
      setResetLoading(true);
      const res = await api.confirmPasswordReset({
        token: resetToken.trim(),
        password: resetPassword,
        confirm_password: resetConfirmPassword,
      });

      setResetMessage(res?.message || "Password reset successful.");
      setResetPassword("");
      setResetConfirmPassword("");
      setResetToken("");

      setTimeout(() => {
        setShowForgot(false);
        setResetMode("request");
        setResetMessage("");
      }, 1200);
    } catch (err) {
      setResetError(err.message || "Failed to reset password.");
    } finally {
      setResetLoading(false);
    }
  };

  const closeForgotModal = () => {
    setShowForgot(false);
    setResetMode("request");
    setResetError("");
    setResetMessage("");
    setResetPassword("");
    setResetConfirmPassword("");
    setResetToken("");
  };

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    if (!username.trim()) return setError("Username is required");
    if (!password) return setError("Password is required");

    try {
      setLoading(true);

      const res = await api.login({ username, password });

      const authUser = normalizeAuthResponse(res);

      if (!authUser?.access_token) {
        throw new Error("Login response missing access token.");
      }

      setCurrentUser(authUser, remember);

      router.replace(
        authUser.role === "viewer"
          ? "/history"
          : "/dashboard"
      );
    } catch (err) {
      setError(err.message || "Invalid credentials");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell showHeader={false}>
      <div className="relative overflow-hidden bg-slate-950 text-slate-100">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_0%,rgba(239,68,68,0.25),transparent_32%),radial-gradient(circle_at_80%_12%,rgba(148,163,184,0.15),transparent_30%)]" />
        <PublicHeader active="login" />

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
              Flare
            </h1>

            <p className="mt-2 text-sm text-slate-400 leading-relaxed">
              Sign in to manage alerts.
            </p>

            {error && (
              <div className="mt-4 rounded-xl border border-red-900 bg-red-950/50 p-3 text-sm text-red-200">
                {error}
              </div>
            )}

            <label className="mt-6 block text-sm text-slate-200">
              Username
            </label>

            <input
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 p-3 focus:border-red-500 outline-none text-white"
            />

            <label className="mt-4 block text-sm font-medium text-slate-200">
              Password
            </label>

            <div className="mt-2 flex items-center gap-2">
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950 p-3 focus:border-red-500 outline-none text-white"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="rounded-xl border border-slate-700 px-3 py-2 hover:bg-slate-800 shrink-0"
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-sm">
              <label className="flex cursor-pointer items-center gap-3 select-none">
                <button
                  type="button"
                  onClick={() => setRemember(!remember)}
                  className={`relative h-6 w-11 rounded-full transition ${
                    remember ? "bg-red-600" : "bg-slate-700"
                  }`}
                >
                  <span
                    className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition ${
                      remember ? "left-5" : "left-0.5"
                    }`}
                  />
                </button>

                <span className="text-sm text-slate-300 whitespace-nowrap">
                  Remember me
                </span>
              </label>

              <button
                type="button"
                onClick={() => setShowForgot(true)}
                className="text-red-400 hover:text-red-300 ml-auto"
              >
                Forgot password?
              </button>
            </div>

            <div
              ref={googleButtonRef}
              className="mt-4 flex w-full justify-center overflow-hidden rounded-xl"
            >
              <GoogleLogin
                onSuccess={handleGoogleLoginSuccess}
                onError={() => setError("Google login failed")}
                useOneTap={false}
                width={String(googleButtonWidth)}
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="mt-4 w-full rounded-xl bg-red-600 p-3 font-semibold text-white hover:bg-red-500 disabled:opacity-60 transition"
            >
              {loading ? "Logging in..." : "Login"}
            </button>

            <p className="mt-4 text-center text-sm text-slate-400">
              No account?{" "}
              <Link href="/signup" className="text-red-400 hover:text-red-300">
                Sign up
              </Link>
            </p>
          </form>
        </FormMotionContainer>

        {/* FORGOT PASSWORD MODAL */}
        {showForgot && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
            <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6">
              <div className="flex gap-2 rounded-xl border border-slate-800 bg-slate-950 p-1 text-sm">
                <button
                  type="button"
                  onClick={() => setResetMode("request")}
                  className={`flex-1 rounded-lg px-3 py-2 ${
                    resetMode === "request"
                      ? "bg-red-600 text-white"
                      : "text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  Request link
                </button>

                <button
                  type="button"
                  onClick={() => setResetMode("confirm")}
                  className={`flex-1 rounded-lg px-3 py-2 ${
                    resetMode === "confirm"
                      ? "bg-red-600 text-white"
                      : "text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  Set password
                </button>
              </div>

              <h2 className="mt-5 text-lg font-semibold text-white">
                Reset Password
              </h2>

              <p className="mt-2 text-sm text-slate-400">
                {resetMode === "request"
                  ? "Enter your account email. If it exists, we will send a one-time reset link."
                  : "Choose a new password for this reset link."}
              </p>

              {resetError && (
                <div className="mt-4 rounded-xl border border-red-900 bg-red-950/50 p-3 text-sm text-red-200">
                  {resetError}
                </div>
              )}

              {resetMessage && (
                <div className="mt-4 rounded-xl border border-emerald-900 bg-emerald-950/50 p-3 text-sm text-emerald-200">
                  {resetMessage}
                </div>
              )}

              {resetMode === "request" ? (
                <input
                  value={emailReset}
                  onChange={(e) => setEmailReset(e.target.value)}
                  placeholder="Email"
                  className="mt-4 w-full rounded-xl border border-slate-700 bg-slate-950 p-3 text-white outline-none focus:border-red-500"
                />
              ) : (
                <div className="mt-4 space-y-3">
                  <input
                    type="password"
                    value={resetPassword}
                    onChange={(e) => setResetPassword(e.target.value)}
                    placeholder="New password"
                    className="w-full rounded-xl border border-slate-700 bg-slate-950 p-3 text-white outline-none focus:border-red-500"
                  />

                  <input
                    type="password"
                    value={resetConfirmPassword}
                    onChange={(e) => setResetConfirmPassword(e.target.value)}
                    placeholder="Confirm new password"
                    className="w-full rounded-xl border border-slate-700 bg-slate-950 p-3 text-white outline-none focus:border-red-500"
                  />
                </div>
              )}

              <div className="mt-5 flex justify-end gap-3">
                <button
                  type="button"
                  onClick={closeForgotModal}
                  className="rounded-xl border border-slate-700 px-4 py-2 text-white hover:bg-slate-800"
                >
                  Cancel
                </button>

                <button
                  type="button"
                  disabled={resetLoading}
                  onClick={
                    resetMode === "request"
                      ? handleForgotPassword
                      : handleConfirmPasswordReset
                  }
                  className="rounded-xl bg-red-600 px-4 py-2 text-white transition hover:bg-red-500 disabled:opacity-60"
                >
                  {resetLoading
                    ? "Processing..."
                    : resetMode === "request"
                      ? "Send link"
                      : "Reset password"}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
