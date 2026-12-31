// Signs in as the first admin of a product with a new database, and writes the plan by
// which the weak-point scanner (ZAP) looks at what a signed-in person is sent. It finds the
// addresses in the code of the screens. What it can't find there, such as an address that
// needs a date, can be added by a person: "scan_paths" in targets.json.
//
// It chooses a new password and sets up the second factor, so it runs once per database.
import { createHmac } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const targets = JSON.parse(readFileSync(new URL("./targets.json", import.meta.url), "utf8"));
const base = process.env.BASE_URL ?? "http://localhost:8080";
const folder = process.argv[2] ?? "scan";
const cookies = new Map();

function fail(message) {
  console.error(message);
  process.exit(1);
}

async function call(path, body) {
  const headers = { Cookie: [...cookies].map(([name, value]) => `${name}=${value}`).join("; ") };
  if (body) {
    headers["Content-Type"] = "application/json";
    headers["X-XSRF-TOKEN"] = cookies.get("XSRF-TOKEN") ?? "";
  }
  const response = await fetch(base + path, {
    method: body ? "POST" : "GET",
    headers,
    body: body && JSON.stringify(body),
    redirect: "manual",
  });
  for (const cookie of response.headers.getSetCookie()) {
    const [pair] = cookie.split(";");
    const at = pair.indexOf("=");
    cookies.set(pair.slice(0, at), pair.slice(at + 1));
  }
  return response;
}

async function step(path, body) {
  const response = await call(path, body);
  if (!response.ok) fail(`Signing in failed at ${path}: ${response.status}`);
  return response.json();
}

/** The code an authenticator app would show for this key now (RFC 6238). */
function code(key) {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  const bits = [...key].map((sign) => alphabet.indexOf(sign).toString(2).padStart(5, "0")).join("");
  const bytes = Buffer.from((bits.match(/.{8}/g) ?? []).map((eight) => parseInt(eight, 2)));
  const time = Buffer.alloc(8);
  time.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30_000)));
  const hash = createHmac("sha1", bytes).update(time).digest();
  const start = hash[hash.length - 1] & 0x0f;
  return String((hash.readUInt32BE(start) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}

/** Every address of the server that stands in the code of the screens. */
function namedByScreens() {
  const folder = fileURLToPath(new URL("../frontend/src", import.meta.url));
  const files = existsSync(folder) ? readdirSync(folder, { recursive: true }) : [];
  const code = files
    .filter((name) => /\.tsx?$/.test(name) && !/\.test\.tsx?$/.test(name))
    .map((name) => readFileSync(join(folder, name), "utf8"))
    .join("\n");
  // Whole addresses only: one with an id in it is known when somebody opens the page.
  const found = [...code.matchAll(/["'`](\/api\/[\w/.-]+)(?=["'`?])/g)].map(([, path]) => path);
  return [...new Set(found)].filter((path) => !path.startsWith("/api/sign-")).sort();
}

await call("/api/sign-in/options");
const { next } = await step("/api/sign-in", {
  email: process.env.E2E_EMAIL,
  password: process.env.E2E_PASSWORD,
});
if (next !== "NEW_PASSWORD") fail("This needs a new database: the first admin has signed in before.");
await step("/api/sign-in/new-password", { password: `${process.env.E2E_PASSWORD} and mine` });
const { secret } = await step("/api/sign-in/code-setup");
await step("/api/sign-in/code", { code: code(secret) });

// A scan of "please sign in" would pass and show nothing, so every address must answer.
const paths = targets.scan_paths ?? ["/api/me"];
for (const path of paths) {
  const response = await call(path);
  if (response.status !== 200) fail(`${path} answered ${response.status} to the signed-in admin.`);
}
// The screens only write to some of the others, or read them with more than the address.
for (const path of namedByScreens().filter((one) => !paths.includes(one))) {
  const { status } = await call(path);
  if (status >= 500) fail(`${path} answered ${status} to the signed-in admin.`);
  if (status === 200) paths.push(path);
  else if (status !== 404 && status !== 405) console.log(`Not scanned: ${path} answered ${status}.`);
}

const session = [...cookies].map(([name, value]) => `${name}=${value}`).join("; ");
// JSON is also YAML, which is what the scanner reads.
const plan = {
  env: {
    contexts: [{ name: "product", urls: [base] }],
    parameters: { failOnError: true },
  },
  jobs: [
    {
      type: "requestor",
      requests: paths.map((path) => ({
        url: base + path,
        method: "GET",
        headers: [`Cookie: ${session}`],
        responseCode: 200,
      })),
    },
    { type: "passiveScan-wait" },
    {
      type: "report",
      parameters: { template: "traditional-json", reportDir: "/zap/wrk", reportFile: "signed-in.json" },
    },
  ],
};
mkdirSync(folder, { recursive: true });
writeFileSync(`${folder}/plan.yaml`, JSON.stringify(plan, null, 2));
console.log(`Signed in. ${paths.length} addresses are ready to scan: ${paths.join(", ")}`);
