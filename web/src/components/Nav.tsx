import { useLessons } from "../api/queries";
import type { Route } from "../router";
import Barrier from "./Barrier";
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
] as const;

export default function Nav({ current, web }: Props) {
  const waiting = useLessons().data?.filter((one) => one.status === "waiting").length ?? 0;
  return (
    <header className="bg-band text-on print:hidden">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-1 gap-y-2 px-4 py-3 font-head text-lg font-medium">
        <a href="#/" className="mr-auto flex items-center gap-2 text-xl font-semibold lg:mr-3">
          <Barrier size={30} />
          Software factory
        </a>
        {/* On a phone the pages go under the name, all of them in sight. */}
        <div className="order-last flex w-full flex-wrap text-base lg:order-none lg:mr-auto lg:w-auto lg:gap-1 lg:text-lg">
        {LINKS.map((link) => (
          <a
            key={link.page}
            href={link.href}
            aria-current={current === link.page ? "page" : undefined}
            className="rounded-lg px-3 py-1.5 hover:bg-band-soft aria-[current=page]:bg-band-soft"
          >
            {link.label}
            {link.page === "lessons" && waiting > 0 && (
              <span className="ml-1.5 rounded-full bg-pink px-2 py-0.5 text-sm text-pinkink">
                {waiting}
                <span className="sr-only"> waiting</span>
              </span>
            )}
          </a>
        ))}
        </div>
        <a href="#/new" className="rounded-lg bg-on px-4 py-2 font-semibold text-band hover:bg-white">
          New request
        </a>
        {web && <SignOut />}
      </nav>
    </header>
  );
}
