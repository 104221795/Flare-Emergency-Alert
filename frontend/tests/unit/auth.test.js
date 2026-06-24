import { describe, expect, it } from "vitest";
import { clearCurrentUser, getCurrentUser, setCurrentUser } from "@/lib/auth";

describe("auth storage helpers", () => {
  it("stores remembered users in localStorage", () => {
    setCurrentUser({ username: "admin" }, true);
    expect(JSON.parse(localStorage.getItem("currentUser"))).toEqual({ username: "admin" });
    expect(getCurrentUser()).toEqual({ username: "admin" });
  });

  it("stores non-remembered users in sessionStorage", () => {
    setCurrentUser({ username: "temporary" }, false);
    expect(JSON.parse(sessionStorage.getItem("currentUser"))).toEqual({ username: "temporary" });
    expect(getCurrentUser()).toEqual({ username: "temporary" });
  });

  it("clears both storage locations", () => {
    localStorage.setItem("currentUser", JSON.stringify({ username: "a" }));
    sessionStorage.setItem("currentUser", JSON.stringify({ username: "b" }));
    clearCurrentUser();
    expect(getCurrentUser()).toBeNull();
  });

  it("returns null for invalid JSON", () => {
    localStorage.setItem("currentUser", "not-json");
    expect(getCurrentUser()).toBeNull();
  });
});
