import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  // What a list or a form left with this step of the history isn't for the next test.
  window.history.replaceState(null, "");
});
