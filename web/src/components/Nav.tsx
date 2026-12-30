import { useHome, useHomeRuns, useLessons } from "../api/queries";
import type { Route } from "../router";
import Barrier from "./Barrier";
import { IconButton } from "./Button";
import Icon from "./Icon";
import { PLACES, type Place } from "./places";
import SignOut from "./SignOut";
import Tip from "./Tip";

interface Props {
  current: Route["page"];
  web: boolean;
  /** With its words. Without them, only the pictures are there. */
  full: boolean;
  /** What a click on the button at its top does now. */
  button: string;
  onFold: () => void;
  /** Something was chosen, so a menu that lies over the page can go. */
  onGo?: () => void;
}

/** The words fade, and the pictures stay where they are. */
const fade = (full: boolean) => `whitespace-nowrap transition-opacity duration-150 ${full ? "" : "opacity-0"}`;

/** The menu: where everything is, and how much waits for you there. */
export default function Nav({ current, web, full, button, onFold, onGo }: Props) {
  const home = useHome().data;
  const lessons = useLessons().data?.filter((one) => one.status === "waiting").length ?? 0;
  const waiting: Partial<Record<Route["page"], number>> = { today: useHomeRuns().filter((run) => run.needs_you).length, lessons };
  const row = "relative flex min-h-9 items-center gap-3 rounded-lg px-2.5 font-medium transition-colors low:min-h-8 pointer-coarse:min-h-11";
  const link = (place: Place) => {
    const count = waiting[place.page] ?? 0;
    const here = current === place.page;
    return (
      <li key={place.page}>
        <Tip words={place.label} beside off={full}>
          <a
            href={place.href}
            onClick={onGo}
            aria-current={here ? "page" : undefined}
            className={`${row} text-mute hover:bg-soft hover:text-ink aria-[current=page]:bg-chosen aria-[current=page]:font-semibold aria-[current=page]:text-primary`}
          >
            {here && (
              <span aria-hidden="true" style={{ viewTransitionName: "menu-here" }} className="absolute top-2 bottom-2 -left-3 w-[3px] rounded-r-full bg-primary" />
            )}
            <span className="relative">
              <Icon name={place.icon} />
              {/* Without the words there is no room for the number, so a dot says it. */}
              {count > 0 && !full && <span aria-hidden="true" className="absolute -top-0.5 -right-0.5 size-2 rounded-full bg-attn ring-2 ring-sheet" />}
            </span>
            <span className={fade(full)}>{place.label}</span>
            {count > 0 && (
              <span className={`ml-auto rounded-full bg-attn px-1.5 text-xs leading-5 font-semibold text-attnink tabular-nums ${fade(full)}`}>
                {count}
                <span className="sr-only"> {count === 1 ? "waits" : "wait"} for you</span>
              </span>
            )}
          </a>
        </Tip>
      </li>
    );
  };
  return (
    <nav aria-label="Main" className="flex h-full flex-col px-3">
      <div className="flex h-(--bar) shrink-0 items-center gap-1">
        {/* It stands over the pictures, which never move. So another click on the same spot undoes the last one. */}
        <span className="grid w-10 shrink-0 place-items-center">
          <IconButton icon={full ? "fold" : "unfold"} label={button} beside={!full} aria-expanded={full} onClick={onFold} />
        </span>
        <a href="#/" onClick={onGo} className={`flex items-center gap-2.5 rounded-lg p-1.5 font-head text-lg font-semibold ${fade(full)} ${full ? "" : "invisible"}`}>
          <Barrier size={26} />
          Software factory
        </a>
      </div>
      <Tip words="New request" beside off={full}>
        <a href="#/new" onClick={onGo} aria-current={current === "new" ? "page" : undefined} className={`${row} mt-2 mb-1 shrink-0 bg-primary font-semibold text-primaryink shadow-card hover:bg-primarydeep`}>
          <Icon name="plus" />
          <span className={fade(full)}>New request</span>
        </a>
      </Tip>
      {/* Only the places scroll if there is no room for all of them. The rest stays where it is. */}
      <div className="-mx-3 min-h-0 flex-1 overflow-x-clip overflow-y-auto px-3 pb-1 [scrollbar-width:none]">
        {PLACES.map((group) => (
          <section key={group.title} aria-label={group.title}>
            <div className="relative flex h-9 items-end pb-1.5 low:h-7 low:pb-1">
              <h2 className={`px-2.5 text-xs text-mute ${fade(full)}`}>{group.title}</h2>
              <span aria-hidden="true" className={`absolute inset-x-1.5 bottom-3.5 border-t border-rule transition-opacity low:bottom-3 ${full ? "opacity-0" : ""}`} />
            </div>
            <ul className="space-y-0.5">{group.places.map(link)}</ul>
          </section>
        ))}
      </div>
      {/* Whoever signed in can sign out, also in a small menu and when nothing can be read. */}
      <div className="shrink-0 pt-2 pb-3">
        {web && !full && <SignOut small />}
        <div className="flex min-h-9 items-center gap-2.5 pl-1">
          {home?.me && (
            <>
              <span aria-hidden="true" className="grid size-8 shrink-0 place-items-center rounded-full bg-soft text-sm font-semibold text-mute">
                {home.me.login.charAt(0).toUpperCase()}
              </span>
              <span className={`min-w-0 flex-1 text-sm leading-tight ${fade(full)}`}>
                <span className="block truncate font-semibold">{home.me.login}</span>
                <span className="block text-mute">{home.me.approver ? "Can approve" : "Can ask"}</span>
              </span>
            </>
          )}
          {web && full && <SignOut small={false} />}
        </div>
      </div>
    </nav>
  );
}
