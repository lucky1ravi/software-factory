import { onlineManager } from "@tanstack/react-query";
import { describe, expect, it, vi } from "vitest";
import { ApiError, get, mayPass, NO_ANSWER, onUnsure, post, put, putFile, TOO_LATE } from "./client";
import { newQueries } from "./queries";

function answers(status: number, body: string) {
  const fetch = vi.fn().mockResolvedValue(new Response(body, { status }));
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

describe("the calls to the server", () => {
  it("send the anti-forgery value from the cookie back", async () => {
    document.cookie = "XSRF-TOKEN=abc123";
    const fetch = answers(200, "{}");
    await post("/api/team", { a: 1 });
    expect(fetch.mock.calls[0]?.[1].headers["X-XSRF-TOKEN"]).toBe("abc123");
  });

  it("show the server's own words for a problem", async () => {
    answers(409, '{"detail":"This email address is taken."}');
    await expect(post("/api/team")).rejects.toEqual(
      new ApiError(409, "This email address is taken."),
    );
  });

  it("say in plain words that the app can't be reached", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(get("/api/team")).rejects.toMatchObject({
      status: NO_ANSWER,
      message: "The app can't be reached. Check your connection and try again.",
    });
  });

  it("don't claim that a change failed when its answer got lost", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(post("/api/team")).rejects.toThrow("we can't tell whether this was saved");
  });

  it.each([502, 503, 504])("turn a page of the load balancer (%i) into plain words", async (status) => {
    answers(status, "<html><h1>Bad Gateway</h1></html>");
    await expect(get("/api/team")).rejects.toMatchObject({
      status,
      message: "The app isn't available right now. Try again in a few minutes.",
    });
  });

  it.each([502, 504])("don't claim that a change failed when what is between gave up (%i)", async (status) => {
    const again = vi.fn();
    onUnsure(again);
    answers(status, "<html>");
    await expect(put("/api/team/7")).rejects.toThrow("we can't tell whether this was saved");
    expect(again).toHaveBeenCalledOnce();
    // The app's own words are clear.
    answers(status, '{"detail":"The bank doesn\'t answer. Nothing was paid."}');
    await expect(put("/api/team/7")).rejects.toThrow("Nothing was paid.");
    expect(again).toHaveBeenCalledOnce();
  });

  it("say that a change wasn't sent when the computer is offline", async () => {
    const again = vi.fn();
    onUnsure(again);
    vi.spyOn(navigator, "onLine", "get").mockReturnValue(false);
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(post("/api/team")).rejects.toThrow("You are offline, so this wasn't sent.");
    expect(again).not.toHaveBeenCalled();
    vi.restoreAllMocks();
  });

  it("aren't waited for longer than a minute, and a file not longer than ten", async () => {
    const limit = vi.spyOn(AbortSignal, "timeout").mockImplementation(() => AbortSignal.abort(new DOMException("", "TimeoutError")));
    vi.stubGlobal("fetch", vi.fn((_: string, init?: RequestInit) => Promise.reject(init?.signal?.reason)));
    const late = await get("/api/team").catch((error: ApiError) => error);
    expect(late).toMatchObject({ status: TOO_LATE, message: "The app isn't available right now. Try again in a few minutes." });
    await expect(putFile("/api/me/photo", new Blob())).rejects.toThrow("we can't tell whether this was saved");
    expect(limit.mock.calls).toEqual([[60_000], [600_000]]);
    vi.restoreAllMocks();
  });

  it("don't take a web page for data", async () => {
    answers(200, "<html></html>");
    await expect(get("/api/team")).rejects.toThrow("isn't available right now");
  });

  function keys(fetch: ReturnType<typeof answers>): string[] {
    return fetch.mock.calls.map((call) => call[1].headers["Idempotency-Key"]);
  }

  it("send the same key again after a lost answer, and a new one for something new", async () => {
    const fetch = vi.fn().mockRejectedValueOnce(new TypeError("Failed to fetch"));
    fetch.mockImplementation(() => Promise.resolve(new Response("{}")));
    vi.stubGlobal("fetch", fetch);
    await expect(post("/api/orders", { a: 1 })).rejects.toThrow();
    await post("/api/orders", { a: 1 });
    await post("/api/orders", { a: 1 });
    await post("/api/orders", { a: 2 });
    const [lost, again, another, other] = keys(fetch);
    expect(lost).toMatch(/^[0-9a-f]{32}$/);
    expect(again).toBe(lost);
    expect(new Set([again, another, other]).size).toBe(3);
  });

  it("send one key for a double click", async () => {
    const fetch = vi.fn().mockImplementation(() => Promise.resolve(new Response("{}")));
    vi.stubGlobal("fetch", fetch);
    await Promise.all([post("/api/orders", { b: 1 }), post("/api/orders", { b: 1 })]);
    expect(new Set(keys(fetch)).size).toBe(1);
  });

  it("make a new key when the server refused, or after ten minutes", async () => {
    const refused = vi.fn().mockImplementation(() => Promise.resolve(new Response("{}", { status: 409 })));
    vi.stubGlobal("fetch", refused);
    await expect(post("/api/orders", { c: 1 })).rejects.toThrow();
    await expect(post("/api/orders", { c: 1 })).rejects.toThrow();
    expect(new Set(keys(refused)).size).toBe(2);
    vi.useFakeTimers();
    const lost = vi.fn().mockRejectedValue(new TypeError("Failed to fetch"));
    vi.stubGlobal("fetch", lost);
    await expect(post("/api/orders", { d: 1 })).rejects.toThrow();
    vi.advanceTimersByTime(11 * 60 * 1000);
    await expect(post("/api/orders", { d: 1 })).rejects.toThrow();
    vi.useRealTimers();
    expect(new Set(keys(lost)).size).toBe(2);
  });

  it("ask again only when the fault may pass", () => {
    expect([NO_ANSWER, 500, 503].map((s) => mayPass(new ApiError(s, "")))).toEqual([true, true, true]);
    expect([401, 403, 404, 409].map((s) => mayPass(new ApiError(s, "")))).toEqual(
      [false, false, false, false],
    );
  });
});

describe("the pages", () => {
  it("try and say so without a connection, instead of waiting for it", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    onlineManager.setOnline(false);
    const { queries, mutations } = newQueries().getDefaultOptions();
    expect([queries?.networkMode, mutations?.networkMode]).toEqual(["always", "always"]);
    const asked = newQueries().fetchQuery({ queryKey: ["x"], queryFn: () => get("/x"), retry: false });
    await expect(asked).rejects.toThrow("The app can't be reached.");
    onlineManager.setOnline(true);
  });

  it("try twice more what may pass, but not after a long wait", () => {
    const again = newQueries().getDefaultOptions().queries?.retry as (times: number, error: Error) => boolean;
    const after = (times: number, status: number) => again(times, new ApiError(status, ""));
    expect([after(0, NO_ANSWER), after(1, 503), after(2, 503)]).toEqual([true, true, false]);
    expect([after(0, 403), after(0, TOO_LATE)]).toEqual([false, false]);
  });
});
