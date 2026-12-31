/** All calls to the server go through here. */

/** The status of a call that got no answer at all. */
export const NO_ANSWER = 0;

const UNREACHABLE = "The app can't be reached. Check your connection and try again.";
// The change may have arrived although its answer didn't. Saying that it failed could be wrong.
const UNKNOWN =
  "The connection was lost, so we can't tell whether this was saved. Check it before you try again.";
const NOT_NOW = "The app isn't available right now. Try again in a few minutes.";
const SIGNED_OUT = "Your sign-in had ended. Sign in, and then try again.";
const NOT_ALLOWED = "You aren't allowed to do this. An admin can change that.";
const GONE = "This isn't there any more. Load the page again.";
const FAILED = "That didn't work. Try again.";

function usualWords(status: number): string {
  if (status === 401) {
    return SIGNED_OUT;
  }
  if (status === 403) {
    return NOT_ALLOWED;
  }
  if (status === 404) {
    return GONE;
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
    /** What is wrong with each field of a form, by its name. */
    readonly fields: Record<string, string> = {},
    /** How the thing is now, when somebody else changed it meanwhile. */
    readonly current?: unknown,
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
    throw new ApiError(NO_ANSWER, init.method ? UNKNOWN : UNREACHABLE);
  }
  const { isData, body } = read(text);
  if (!response.ok) {
    const told = (body ?? {}) as { detail?: unknown; fields?: Record<string, string>; current?: unknown };
    const { detail } = told;
    // A wrong password is a 401 too, but there nobody was signed in.
    if (response.status === 401 && !path.startsWith("/api/sign-in")) {
      tellSignedOut();
    }
    throw new ApiError(
      response.status,
      typeof detail === "string" ? detail : usualWords(response.status),
      told.fields,
      told.current,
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

async function send<T>(
  method: "POST" | "PUT" | "DELETE",
  path: string,
  data?: unknown,
  more: Record<string, string> = {},
): Promise<T> {
  const file = data instanceof Blob;
  return (await call(path, {
    method,
    headers: {
      "Content-Type": file ? data.type : "application/json",
      "X-XSRF-TOKEN": antiForgeryToken(),
      ...more,
    },
    body: file ? data : data === undefined ? undefined : JSON.stringify(data),
  })) as T;
}

/** So long the same thing sent again counts as another try, not as a second one. */
const SAME_FOR = 10 * 60 * 1000;
const open = new Map<string, { key: string; since: number }>();

/** 16 random bytes. `crypto.randomUUID` is missing on a page without HTTPS. */
function newKey(): string {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");
}

/**
 * Sends something new. A double click, or another try after a lost answer, has the same
 * key as before, and with `Once` the server then does it only once.
 */
export async function post<T>(path: string, data?: unknown): Promise<T> {
  const what = `${path} ${JSON.stringify(data)}`;
  const before = open.get(what);
  const mine = before && Date.now() - before.since < SAME_FOR ? before : { key: newKey(), since: Date.now() };
  open.set(what, mine);
  try {
    const answer = await send<T>("POST", path, data, { "Idempotency-Key": mine.key });
    open.delete(what);
    return answer;
  } catch (error) {
    // Without a clear answer it may have worked, so the next try has to be the same call.
    if (!(error instanceof ApiError && mayPass(error))) {
      open.delete(what);
    }
    throw error;
  }
}

/** Changes something that is there. Send the version that the person saw, see ChangedMeanwhile. */
export function put<T>(path: string, data?: unknown): Promise<T> {
  return send("PUT", path, data);
}

export function putFile<T>(path: string, file: Blob): Promise<T> {
  return send("PUT", path, file);
}

export function remove<T>(path: string): Promise<T> {
  return send("DELETE", path);
}
