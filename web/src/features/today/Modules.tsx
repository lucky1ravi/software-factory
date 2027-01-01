import { useModules } from "../../api/queries";
import type { PlannedModule, PlannedProduct } from "../../api/types";
import { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";
import Icon from "../../components/Icon";
import Tag, { type Tone } from "../../components/Tag";
import { runLink } from "../../router";
import { many, usd } from "../../format";

const STATES: Record<PlannedModule["state"], { label: string; tone: Tone }> = {
  done: { label: "Done", tone: "ok" },
  needs_you: { label: "Needs you", tone: "attn" },
  under_way: { label: "Under way", tone: "info" },
  starting: { label: "Sent, the factory is starting it", tone: "info" },
  stopped: { label: "Stopped", tone: "warn" },
  not_started: { label: "Not started", tone: "quiet" },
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
    <details className="mt-1 text-sm">
      <summary className="w-fit text-mute hover:text-ink">What it covers</summary>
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
  // The plan is looked at first when the finished milestone gives a reason, and it wasn't yet.
  const reason = last.changed_product === true || last.open_faults > 0;
  const first = reason && product.app_exists && (product.planned_at ?? "") < (last.finished_at ?? "");
  return (
    <Card
      title={`${product.app}: ${last.id} is done`}
      about={
        <>
          {last.name} is finished
          {last.open_faults > 0 ? `, with ${many(last.open_faults, "open point")}` : ""}.{" "}
          {first && `${last.changed_product ? "It changed requirements of the product" : "It left open points"}, so look at the plan before the next one. `}
          {last.run_id && <a href={runLink(last.run_id)} className="link">See what was built</a>}
        </>
      }
    >
      <div className="flex flex-wrap items-center gap-x-5 gap-y-3 rounded-lg bg-soft px-4 py-3">
        <p className="min-w-0 flex-1 basis-56">
          Next: <span className="font-semibold">{next.id}</span> {next.name}
        </p>
        <div className="flex flex-wrap gap-2">
          {product.app_exists && (product.planned_at ?? "") < (last.finished_at ?? "") && (
            <a href="#/new" onClick={() => fillReview(product, last)} aria-label={`Review the plan of ${product.app} first`} className={`${BUTTON} ${first ? LOOKS.main : LOOKS.plain}`}>
              Review the plan first
            </a>
          )}
          <a href="#/new" onClick={() => fill(product, next)} aria-label={`Start next module of ${product.app}: ${next.id}`} className={`${BUTTON} ${first ? LOOKS.plain : LOOKS.main}`}>
            Start {next.id}
            <Icon name="forward" size={18} />
          </a>
        </div>
      </div>
    </Card>
  );
}

/**
 * How a module can be started now. "early" means its design can be made while the one
 * module it waits for is built. Two modules at most are in hand.
 */
function startOf(product: PlannedProduct, module: PlannedModule): "now" | "early" | null {
  if (module.state !== "not_started" && module.state !== "stopped") return null;
  if (product.ready === false) return null;
  const busy = product.modules.filter((m) => BUSY.includes(m.state));
  if (busy.length > 1) return null;
  if (module.waits_for.length === 0) return "now";
  const [before] = busy;
  return before && before.designed && module.waits_for.every((id) => id === before.id) ? "early" : null;
}

function Row({ product, module }: { product: PlannedProduct; module: PlannedModule }) {
  const open = module.state === "not_started" || module.state === "stopped";
  const waits = open && module.waits_for.length > 0;
  const done = module.state === "done";
  // Unlocked milestones of the same wave don't need each other.
  const beside = product.modules
    .filter((m) => m !== module && (module.wave ?? 0) > 0 && m.wave === module.wave && m.state !== "done")
    .map((m) => m.id);
  const how = startOf(product, module);
  const start = how === "early" ? "Design early" : module.state === "stopped" ? "Start again" : "Start";
  const about = [
    module.release !== null && `Release ${module.release}`,
    waits && `Waits for ${module.waits_for.join(" and ")}`,
    open && !waits && beside.length > 0 && `Can be built at the same time as ${beside.join(" and ")}`,
    (module.requirements ?? 0) > 0 && many(module.requirements ?? 0, "requirement"),
    (module.tasks_all ?? 0) > 0 && `${module.tasks_done ?? 0} of ${many(module.tasks_all ?? 0, "task")} done`,
    (module.approvals ?? 0) > 0 && `You decided ${module.approvals === 1 ? "once" : `${module.approvals} times`}`,
    module.spent_usd > 0 && `${usd(module.spent_usd)} ${done ? "in all" : "so far"}`,
    (module.hours ?? 0) > 0 && `${module.hours} ${module.hours === 1 ? "hour" : "hours"} of work`,
    !done && module.estimate_usd != null && `Likely about ${usd(module.estimate_usd)}${module.estimate_hours ? ` and ${module.estimate_hours} hours` : ""}`,
    !done && (module.requirements ?? 0) > 0 && module.estimate_usd == null && "No estimate yet",
    done && module.open_faults > 0 && many(module.open_faults, "open point"),
  ].filter(Boolean);
  const give = open ? module.needs_from_you ?? [] : [];
  return (
    <li className="flex flex-wrap items-center gap-x-3 gap-y-2 border-t border-rule py-3 first:border-t-0 first:pt-0 last:pb-0">
      <div className="min-w-0 flex-1 basis-56">
        <p className="flex flex-wrap items-center gap-x-2.5 gap-y-1 break-words">
          <span><span className="font-semibold">{module.id}</span> {module.name}</span>
          <Tag tone={STATES[module.state].tone}>{STATES[module.state].label}</Tag>
        </p>
        <p className="text-sm text-mute">{about.join(". ")}</p>
        {module.doing && <p className="text-sm">{module.doing}</p>}
        {give.length > 0 && <p className="text-sm">You must give this first: {give.join("; ")}</p>}
        <Scope module={module} />
      </div>
      {module.run_id && (
        <a href={runLink(module.run_id)} aria-label={`Open ${module.id} of ${product.app}`} className={`${BUTTON} ${LOOKS.plain}`}>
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
export default function Modules({ app, onlyNew }: { app?: string; onlyNew?: boolean }) {
  const products = useModules();
  if (products.error) return <p role="status" className="text-warn">The modules couldn't be read: {products.error.message}</p>;
  return (
    <>
      {products.data?.filter((product) => (!app || product.app === app) && (!onlyNew || !product.app_exists)).map((product) => (
        <Card
          key={product.app}
          title={`${product.app}: milestones`}
          about={`${product.modules.filter((module) => module.state === "done").length} of ${product.modules.length} done`}
          tools={<a href={runLink(product.plan_run, "15-product-plan.md")} className={`${BUTTON} ${LOOKS.plain}`}><Icon name="document" size={18} /> Read the plan</a>}
        >
          {product.ready === false && (
            <p role="status" className="mb-3 rounded-lg bg-soft px-4 py-3 text-sm">
              The design of what all milestones share isn't approved yet. The first milestone can be started after that.
            </p>
          )}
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
