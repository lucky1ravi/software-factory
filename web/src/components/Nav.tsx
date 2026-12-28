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
  { page: "lessons", href: "#/lessons", label: "Lessons" },
  { page: "money", href: "#/money", label: "Money" },
  { page: "report", href: "#/report", label: "Daily report" },
  { page: "alerts", href: "#/alerts", label: "Alerts" },
  { page: "factory", href: "#/factory", label: "Agents" },
  { page: "settings", href: "#/settings", label: "AI providers" },
] as const;

export default function Nav({ current, web }: Props) {
  const waiting = useLessons().data?.filter((one) => one.status === "waiting").length ?? 0;
  return (
    <header className="border-b border-rule bg-sheet print:hidden">
      <nav aria-label="Main" className="mx-auto flex max-w-7xl flex-wrap items-center gap-x-6 px-4">
        <a href="#/" className="flex min-h-14 items-center gap-2 font-head text-lg font-semibold">
          <Barrier size={26} />
          Software factory
        </a>
        {/* On a phone the pages go under the name, all of them in sight. */}
        <div className="order-last flex w-full flex-wrap lg:order-none lg:w-auto lg:self-stretch">
          {LINKS.map((link) => (
            <a
              key={link.page}
              href={link.href}
              aria-current={current === link.page ? "page" : undefined}
              className="flex min-h-10 items-center gap-1.5 border-b-2 border-transparent px-3 font-medium text-mute hover:text-ink aria-[current=page]:border-primary aria-[current=page]:text-ink"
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
        <div className="ml-auto flex items-center gap-2">
          <a href="#/new" className={`${BUTTON} ${LOOKS.main}`}>
            New request
          </a>
          {web && <SignOut />}
        </div>
      </nav>
    </header>
  );
}
