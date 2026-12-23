import { describe, expect, it, vi } from "vitest";
import { ApiError, post } from "./client";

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
});
