/** All calls to the server go through here. */

/** The status of a call that got no answer at all. */
export const NO_ANSWER = 0;

const UNREACHABLE = "The app can't be reached. Check your connection and try again.";
// The change may have arrived although its answer didn't. Saying that it failed could be wrong.
const UNKNOWN =
  "The connection was lost, so we can't tell whether this was saved. Check it before you try again.";
const NOT_NOW = "The app isn't available right now. Try again in a few minutes.";
const SIGNED_OUT = "Your sign-in had ended. Sign in, and then try again.";
const FAILED = "That didn't work. Try again.";

function usualWords(status: number): string {
  if (status === 401) {
    return SIGNED_OUT;
  }
  return [502, 503, 504].includes(status) ? NOT_NOW : FAILED;
}

let tellSignedOut: () => void = () => undefined;

/** Calls `listener` when the server no longer knows who this is. Gives back how to stop it. */
export function onSignedOut(listener: () => void): () => void {
  tellSignedOut = listener;
  return () => {
    tellSignedOut = () => undefined;
  };
}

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

/** What stands in front of the app, such as a load balancer, answers with a page, not with data. */
function read(text: string): { isData: boolean; body: unknown } {
  if (!text) {
    return { isData: true, body: null };
  }
  try {
    return { isData: true, body: JSON.parse(text) };
  } catch {
    return { isData: false, body: null };
  }
}

async function call(path: string, init: RequestInit): Promise<unknown> {
  let response: Response;
  let text: string;
  try {
    response = await fetch(path, { credentials: "same-origin", ...init });
    text = await response.text();
  } catch {
    throw new ApiError(NO_ANSWER, init.method === "POST" ? UNKNOWN : UNREACHABLE);
  }
  const { isData, body } = read(text);
  if (!response.ok) {
    const detail = (body as { detail?: unknown } | null)?.detail;
    // A wrong password is a 401 too, but there nobody was signed in.
    if (response.status === 401 && !path.startsWith("/api/sign-in")) {
      tellSignedOut();
    }
    throw new ApiError(
      response.status,
      typeof detail === "string" ? detail : usualWords(response.status),
    );
  }
  if (!isData) {
    throw new ApiError(response.status, NOT_NOW);
  }
  return body;
}

/** Only what may be gone in a moment is asked again: no answer, or a fault of the server. */
export function mayPass(error: Error): boolean {
  return error instanceof ApiError && (error.status === NO_ANSWER || error.status >= 500);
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
