import { describe, expect, it, vi } from "vitest";
import { ApiError, get, mayPass, NO_ANSWER, post } from "./client";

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

  it("don't take a web page for data", async () => {
    answers(200, "<html></html>");
    await expect(get("/api/team")).rejects.toThrow("isn't available right now");
  });

  it("ask again only when the fault may pass", () => {
    expect([NO_ANSWER, 500, 503].map((s) => mayPass(new ApiError(s, "")))).toEqual([true, true, true]);
    expect([401, 403, 404, 409].map((s) => mayPass(new ApiError(s, "")))).toEqual(
      [false, false, false, false],
    );
  });
});
