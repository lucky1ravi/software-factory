import "@fontsource/barlow/400.css";
import "@fontsource/barlow/500.css";
import "@fontsource/barlow/600.css";
import "@fontsource/barlow-semi-condensed/500.css";
import "@fontsource/barlow-semi-condensed/600.css";
import "./styles.css";

import { QueryCache, QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { ApiError, tryAgain } from "./api/client";
import App from "./App";
import ErrorBoundary from "./components/ErrorBoundary";

const client: QueryClient = new QueryClient({
  queryCache: new QueryCache({
    // A sign-in that ran out leads back to the sign-in screen.
    onError: (error) => {
      if (error instanceof ApiError && error.status === 401) {
        void client.invalidateQueries({ queryKey: ["setup"] });
      }
    },
  }),
  defaultOptions: { queries: { retry: tryAgain, refetchOnWindowFocus: true } },
});

const root = document.getElementById("root");
if (!root) throw new Error("The page has no root element.");

createRoot(root).render(
  <StrictMode>
    <ErrorBoundary>
      <QueryClientProvider client={client}>
        <App />
      </QueryClientProvider>
    </ErrorBoundary>
  </StrictMode>,
);
