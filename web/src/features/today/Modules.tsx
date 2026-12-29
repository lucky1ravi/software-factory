import { useModules } from "../../api/queries";
import type { PlannedModule, PlannedProduct } from "../../api/types";
import { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";
import { runLink } from "../../router";
import { usd } from "../../format";

const STATES: Record<PlannedModule["state"], string> = {
  done: "Done",
  needs_you: "Needs you",
  under_way: "Under way",
  starting: "Sent, the factory is starting it",
  stopped: "Stopped",
  not_started: "Not started",
};

const SCOPE = [
  ["scope_in", "In"],
  ["scope_out", "Not in"],
  ["done_when", "Done when"],
] as const;

const BUSY = ["needs_you", "under_way", "starting"];

/**
 * Fills the New request form with a module's request. The person reads it there and
 * sends it, so nothing starts from this list by itself.
 */
function fill(product: PlannedProduct, module: PlannedModule) {
  // The scope goes with the request, so that the requirements document keeps it.
  const scope = SCOPE.filter(([key]) => module[key].length > 0).map(
    ([key, name]) => `${name}:\n${module[key].map((line) => `- ${line}`).join("\n")}`,
  );
  const draft = {
    title: `${product.app} ${module.id}: ${module.name}`.slice(0, 200),
    want: [module.request, ...scope].join("\n\n"),
    app: product.app_exists ? product.app : "+new",
    new_app_name: product.app_exists ? "" : product.app,
  };
  try {
    sessionStorage.setItem("new-request", JSON.stringify(draft));
  } catch {
    // A browser that keeps nothing shows an empty form.
  }
}

function Scope({ module }: { module: PlannedModule }) {
  const parts = SCOPE.filter(([key]) => module[key].length > 0);
  return (
    <details className="text-sm">
      <summary className="cursor-pointer text-mute underline underline-offset-4">What it covers</summary>
      {parts.map(([key, name]) => (
        <div key={key} className="mt-1">
          <p className="font-semibold">{name}</p>
          <ul className="list-disc pl-5">
            {module[key].map((line) => <li key={line}>{line}</li>)}
          </ul>
        </div>
      ))}
      {/* A plan written before plans said this still has the whole request. */}
      {parts.length === 0 && <p className="mt-1 whitespace-pre-wrap break-words">{module.request}</p>}
    </details>
  );
}

/**
 * Fills the New request form for the product owner: look at the plan again, now that
 * one more module is built. Nothing in the plan changes until the person approves.
 */
function fillReview(product: PlannedProduct, last: PlannedModule) {
  const draft = {
    title: `Review the plan of ${product.app} after ${last.id}`,
    want: [
      `Look again at the product plan of "${product.app}", now that ${last.id} (${last.name}) is built.`,
      "Compare what was built with the plan. Propose changes to the modules that aren't built yet, and say where each open point gets fixed.",
      "Keep built modules with their numbers and names. If nothing needs to change, keep the plan and say so.",
    ].join("\n\n"),
    app: product.app,
    plan_first: true,
  };
  try {
    sessionStorage.setItem("new-request", JSON.stringify(draft));
  } catch {
    // A browser that keeps nothing shows an empty form.
  }
}

/**
 * The module to start when one was just finished and none is being worked on.
 * Null while there is work, or nothing left to start.
 */
function nextOf(product: PlannedProduct) {
  const busy = product.modules.some((m) => BUSY.includes(m.state));
  const finished = product.modules
    .filter((m) => m.state === "done")
    .sort((a, b) => (a.finished_at ?? "").localeCompare(b.finished_at ?? ""));
  const last = finished[finished.length - 1];
  const next = product.modules.find((m) => (m.state === "not_started" || m.state === "stopped") && m.waits_for.length === 0);
  return !busy && last && next ? { last, next } : null;
}

export function useNextModules() {
  const products = useModules();
  return (products.data ?? []).flatMap((product) => {
    const found = nextOf(product);
    return found ? [{ product, ...found }] : [];
  });
}

export function NextModule({ product, last, next }: ReturnType<typeof useNextModules>[number]) {
  return (
    <Card title={`${product.app}: ${last.id} is done`}>
      <p>
        {last.name} is finished
        {last.open_faults > 0 ? `, with ${last.open_faults} open ${last.open_faults === 1 ? "point" : "points"}` : ""}.{" "}
        {last.run_id && (
          <a href={runLink(last.run_id)} className="underline underline-offset-4">See what was built</a>
        )}
      </p>
      <p className="my-2">
        Next: <span className="font-semibold">{next.id}</span> {next.name}
      </p>
      <a href="#/new" onClick={() => fill(product, next)} aria-label={`Start next module of ${product.app}: ${next.id}`} className={`${BUTTON} ${LOOKS.main}`}>
        Start {next.id}
      </a>
      {product.app_exists && (product.planned_at ?? "") < (last.finished_at ?? "") && (
        <a href="#/new" onClick={() => fillReview(product, last)} aria-label={`Review the plan of ${product.app} first`} className={`${BUTTON} ${LOOKS.plain} ml-2`}>
          Review the plan first
        </a>
      )}
    </Card>
  );
}

/**
 * How a module can be started now. "early" means its design can be made while the one
 * module it waits for is built. Two modules at most are in hand.
 */
function startOf(product: PlannedProduct, module: PlannedModule): "now" | "early" | null {
  if (module.state !== "not_started" && module.state !== "stopped") return null;
  const busy = product.modules.filter((m) => BUSY.includes(m.state));
  if (busy.length > 1) return null;
  if (module.waits_for.length === 0) return "now";
  const [before] = busy;
  return before && before.designed && module.waits_for.every((id) => id === before.id) ? "early" : null;
}

function Row({ product, module }: { product: PlannedProduct; module: PlannedModule }) {
  const open = module.state === "not_started" || module.state === "stopped";
  const waits = open && module.waits_for.length > 0;
  const how = startOf(product, module);
  const start = how === "early" ? "Design early" : module.state === "stopped" ? "Start again" : "Start";
  return (
    <li className="flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-rule py-2 first:border-t-0">
      <div className="min-w-0 flex-1 basis-56">
        <p className="break-words">
          <span className="font-semibold">{module.id}</span> {module.name}
        </p>
        <p className="text-sm text-mute">
          {STATES[module.state]}
          {module.release !== null && `, release ${module.release}`}
          {waits && `. Waits for ${module.waits_for.join(" and ")}`}
          {module.spent_usd > 0 && `, ${usd(module.spent_usd)} so far`}
        </p>
        {module.doing && <p className="text-sm">{module.doing}</p>}
        <Scope module={module} />
      </div>
      {module.run_id && (
        <a href={runLink(module.run_id)} aria-label={`Open ${module.id} of ${product.app}`} className="font-semibold underline underline-offset-4">
          Open
        </a>
      )}
      {how && (
        <a href="#/new" onClick={() => fill(product, module)} aria-label={`${start} ${module.id} of ${product.app}`} className={`${BUTTON} ${LOOKS.main}`}>
          {start}
        </a>
      )}
    </li>
  );
}

/** The modules of a product that was planned first, and which one can be started. */
export default function Modules({ app }: { app?: string }) {
  const products = useModules();
  if (products.error) return <p role="status" className="text-warn">The modules couldn't be read: {products.error.message}</p>;
  return (
    <>
      {products.data?.filter((product) => !app || product.app === app).map((product) => (
        <Card key={product.app} title={`${product.app}: modules`}>
          <p className="mb-2 text-sm text-mute">
            {product.modules.filter((module) => module.state === "done").length} of {product.modules.length} done.{" "}
            <a href={runLink(product.plan_run, "15-product-plan.md")} className="underline underline-offset-4">
              Read the plan
            </a>
          </p>
          <ul>
            {product.modules.map((module) => (
              <Row key={module.id} product={product} module={module} />
            ))}
          </ul>
        </Card>
      ))}
    </>
  );
}
