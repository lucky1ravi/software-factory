import "@testing-library/jest-dom/vitest";
import { configure } from "@testing-library/dom";

// On a busy computer, the first page of a test file takes longer than the usual second.
configure({ asyncUtilTimeout: 10_000 });
