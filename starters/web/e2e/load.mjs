// A small load test: many requests at once for a while, then how long they took.
// The targets are in targets.json. Add the product's own important addresses there.
import { readFileSync } from "node:fs";

const targets = JSON.parse(readFileSync(new URL("./targets.json", import.meta.url), "utf8"));
const base = process.env.BASE_URL ?? "http://localhost:8080";
const until = Date.now() + targets.seconds * 1000;
const times = [];
let failed = 0;

async function person(number) {
  for (let turn = number; Date.now() < until; turn += 1) {
    const path = targets.paths[turn % targets.paths.length];
    const started = performance.now();
    try {
      // "Please sign in" is a right answer here. A fault of the server is not.
      const response = await fetch(base + path);
      await response.arrayBuffer();
      if (response.status >= 500) failed += 1;
    } catch {
      failed += 1;
    }
    times.push(performance.now() - started);
  }
}

await Promise.all(Array.from({ length: targets.people_at_once }, (_, i) => person(i)));
times.sort((a, b) => a - b);
const slow = Math.round(times[Math.floor(times.length * 0.95)] ?? Infinity);
console.log(`${times.length} requests, ${failed} failed, 95 of 100 within ${slow} ms`);
if (failed > 0 || slow > targets.slowest_allowed_ms_for_95_of_100) {
  console.error("The load test failed.");
  process.exit(1);
}
