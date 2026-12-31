import { QueryClient } from "@tanstack/react-query";
import { ApiError, mayPass, onUnsure, TOO_LATE } from "./client";

/** After a long wait, trying again by itself would only make the person wait once more. */
const waited = (error: Error) => error instanceof ApiError && error.status === TOO_LATE;

/** How all pages ask the server. */
export function newQueries(): QueryClient {
  const queries = new QueryClient({
    defaultOptions: {
      // "always": without a connection it is tried, and the page says so. The library's own way
      // is to wait for the connection without a word.
      queries: {
        networkMode: "always",
        refetchOnReconnect: true,
        retry: (times, error) => times < 2 && mayPass(error) && !waited(error),
      },
      mutations: { networkMode: "always" },
    },
  });
  // Whatever a change without a clear answer did, the pages show it as soon as they can.
  onUnsure(() => void queries.invalidateQueries());
  return queries;
}
