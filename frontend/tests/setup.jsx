import React from "react";
import "@testing-library/jest-dom/vitest";
import { vi } from "vitest";

process.env.NEXT_PUBLIC_API_URL ||= "http://backend.test";
process.env.NEXT_PUBLIC_DISPATCH_COUNTDOWN_SECONDS ||= "1";
process.env.NEXT_PUBLIC_EMAIL_COST_PER_MESSAGE ||= "0.02";
process.env.NEXT_PUBLIC_TELEGRAM_COST_PER_BROADCAST ||= "0.10";
process.env.NEXT_PUBLIC_EMAIL_NAME ||= "Flare Alerts";

globalThis.__TEST_PATHNAME__ = "/";
globalThis.__TEST_ROUTER__ = {
  replace: vi.fn(),
  push: vi.fn(),
  prefetch: vi.fn()
};

vi.mock("next/navigation", () => ({
  useRouter: () => globalThis.__TEST_ROUTER__,
  usePathname: () => globalThis.__TEST_PATHNAME__ || "/"
}));

vi.mock("next/link", () => ({
  default: ({ href, children, ...props }) => (
    <a href={typeof href === "string" ? href : String(href)} {...props}>
      {children}
    </a>
  )
}));

const makeMotionComponent = (tag) =>
  React.forwardRef(function MotionComponent({ children, ...props }, ref) {
    const cleanProps = { ...props };
    delete cleanProps.initial;
    delete cleanProps.animate;
    delete cleanProps.exit;
    delete cleanProps.transition;
    return React.createElement(tag, { ...cleanProps, ref }, children);
  });

vi.mock("framer-motion", () => ({
  AnimatePresence: ({ children }) => <>{children}</>,
  motion: new Proxy({}, { get: (_, tag) => makeMotionComponent(tag) }),
  useReducedMotion: () => false,
}));

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  globalThis.__TEST_PATHNAME__ = "/";
  globalThis.__TEST_ROUTER__ = {
    replace: vi.fn(),
    push: vi.fn(),
    prefetch: vi.fn()
  };
});
