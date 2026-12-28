import { useModules } from "../../api/queries";
import type { PlannedModule, PlannedProduct } from "../../api/types";
import { BUTTON, LOOKS } from "../../components/Button";
import Card from "../../components/Card";
import { runLink } from "../../router";

const STATES: Record<PlannedModule["state"], string> = {
  done: "Done",
  needs_you: "Needs you",
  under_way: "Under way",
  starting: "Sent, the factory is starting it",
  stopped: "Stopped",
  not_started: "Not started",
};

/**
 * Fills the New request form with a module's request. The person reads it there and
 * sends it, so nothing starts from this list by itself.
 */
function fill(product: PlannedProduct, module: PlannedModule) {
  const draft = {
    title: `${product.app} ${module.id}: ${module.name}`.slice(0, 200),
    want: module.request,
    app: product.app_exists ? product.app : "+new",
    new_app_name: product.app_exists ? "" : product.app,
  };
  try {
    sessionStorage.setItem("new-request", JSON.stringify(draft));
  } catch {
    // A browser that keeps nothing shows an empty form.
  }
}

function Row({ product, module }: { product: PlannedProduct; module: PlannedModule }) {
  const open = module.state === "not_started" || module.state === "stopped";
  const waits = open && module.waits_for.length > 0;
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
        </p>
      </div>
      {module.run_id && (
        <a href={runLink(module.run_id)} className="font-semibold underline underline-offset-4">
          Open<span className="sr-only"> {module.id} of {product.app}</span>
        </a>
      )}
      {open && !waits && (
        <a href="#/new" onClick={() => fill(product, module)} className={`${BUTTON} ${LOOKS.main}`}>
          {module.state === "stopped" ? "Start again" : "Start"}
          <span className="sr-only"> {module.id} of {product.app}</span>
        </a>
      )}
    </li>
  );
}

/** The modules of each product that was planned first, and which one can be started. */
export default function Modules() {
  const products = useModules();
  if (products.error) return <p role="status" className="text-warn">The modules couldn't be read: {products.error.message}</p>;
  return (
    <>
      {products.data?.map((product) => (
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
