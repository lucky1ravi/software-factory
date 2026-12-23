/** All calls to the server go through here. */

export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

/** The server puts this value in a cookie, and wants it back with every change. */
function antiForgeryToken(): string {
  const found = document.cookie.match(/(?:^|; )XSRF-TOKEN=([^;]*)/);
  return found?.[1] ? decodeURIComponent(found[1]) : "";
}

async function call(path: string, init: RequestInit): Promise<unknown> {
  const response = await fetch(path, { credentials: "same-origin", ...init });
  const text = await response.text();
  const body: unknown = text ? JSON.parse(text) : null;
  if (!response.ok) {
    const detail = (body as { detail?: string } | null)?.detail;
    throw new ApiError(response.status, detail ?? "That didn't work. Try again.");
  }
  return body;
}

export async function get<T>(path: string): Promise<T> {
  return (await call(path, {})) as T;
}

export async function post<T>(path: string, data?: unknown): Promise<T> {
  return (await call(path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-XSRF-TOKEN": antiForgeryToken(),
    },
    body: data === undefined ? undefined : JSON.stringify(data),
  })) as T;
}
