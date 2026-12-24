export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

async function answer<T>(response: Response): Promise<T> {
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const text =
      body && typeof body === "object" && "error" in body && typeof body.error === "string"
        ? body.error
        : "The app couldn't do that. Look at its window for the reason.";
    throw new ApiError(response.status, text);
  }
  return body as T;
}

async function send(path: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(path, init);
  } catch {
    throw new ApiError(0, "The app isn't running. Start it again, then reload this page.");
  }
}

export async function get<T>(path: string): Promise<T> {
  return answer<T>(await send(path));
}

export async function post<T>(path: string, body: object = {}): Promise<T> {
  return answer<T>(
    await send(path, {
      method: "POST",
      // The server takes a change only with this header, which other sites can't send.
      headers: { "Content-Type": "application/json", "x-factory-app": "1" },
      body: JSON.stringify(body),
    }),
  );
}

/** Asking again helps after a network fault, not after a "no" from the server. */
export function tryAgain(failed: number, error: Error): boolean {
  const refused = error instanceof ApiError && error.status >= 400 && error.status < 500;
  return !refused && failed < 1;
}
