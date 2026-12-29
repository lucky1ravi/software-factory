import { useLessons } from "../api/queries";
import type { Route } from "../router";
import Barrier from "./Barrier";
import { BUTTON, LOOKS } from "./Button";
import SignOut from "./SignOut";

interface Props {
  current: Route["page"];
  web: boolean;
}

const LINKS = [
  { page: "today", href: "#/", label: "Today" },
  { page: "products", href: "#/products", label: "Products" },
  { page: "requests", href: "#/requests", label: "Requests" },
  { page: "teams", href: "#/teams", label: "Teams" },
  { page: "lessons", href: "#/lessons", label: "Lessons" },
  { page: "money", href: "#/money", label: "Money" },
  { page: "report", href: "#/report", label: "Daily report" },
  { page: "alerts", href: "#/alerts", label: "Alerts" },
  { page: "factory", href: "#/factory", label: "Agents" },
  { page: "settings", href: "#/settings", label: "AI providers" },
] as const;

export default function Nav({ current, web }: Props) {
  const waiting = useLessons().data?.filter((one) => one.status === "waiting").length ?? 0;
  // A product's page belongs to Products, and a run to Requests.
  const here = current === "product" ? "products" : current === "run" ? "requests" : current;
  return (
    <header className="border-b border-rule bg-sheet lg:border-r lg:border-b-0 print:hidden">
      {/* Beside the page on a wide screen, and above it on a narrow one. */}
      <nav aria-label="Main" className="flex flex-wrap items-center gap-x-4 px-4 py-2 sm:px-6 lg:sticky lg:top-0 lg:h-screen lg:flex-col lg:flex-nowrap lg:items-stretch lg:gap-1 lg:overflow-y-auto lg:px-3 lg:py-4">
        <a href="#/" className="flex min-h-11 items-center gap-2 font-head text-lg font-semibold lg:px-3">
          <Barrier size={26} />
          Software factory
        </a>
        <div className="ml-auto flex items-center gap-2 lg:order-none lg:my-2 lg:ml-0 lg:flex-col lg:items-stretch">
          <a href="#/new" className={`${BUTTON} ${LOOKS.main}`}>
            New request
          </a>
        </div>
        {/* On a phone the pages go under the name, all of them in sight. */}
        <div className="flex w-full flex-wrap lg:flex-col lg:flex-nowrap lg:gap-0.5">
          {LINKS.map((link) => (
            <a
              key={link.page}
              href={link.href}
              aria-current={here === link.page ? "page" : undefined}
              className="flex min-h-10 items-center justify-between gap-2 rounded-lg px-3 font-medium text-mute hover:bg-soft hover:text-ink aria-[current=page]:bg-soft aria-[current=page]:font-semibold aria-[current=page]:text-ink"
            >
              {link.label}
              {link.page === "lessons" && waiting > 0 && (
                <span className="rounded-full bg-attn px-1.5 text-xs font-semibold text-attnink">
                  {waiting}
                  <span className="sr-only"> waiting</span>
                </span>
              )}
            </a>
          ))}
        </div>
        {web && <div className="lg:mt-auto"><SignOut /></div>}
      </nav>
    </header>
  );
}
