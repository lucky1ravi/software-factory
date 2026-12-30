import { useEffect, useRef, useState, type ReactNode } from "react";

import { useReadAhead } from "../api/queries";
import type { Route } from "../router";
import { useKept } from "../useKept";
import Barrier from "./Barrier";
import { IconButton } from "./Button";
import Crumbs, { useFrom } from "./Crumbs";
import { leave } from "./motion";
import Nav from "./Nav";

interface Props {
  route: Route;
  web: boolean;
  children: ReactNode;
}

/** The menu on a phone. It lies over the page until something is chosen. */
function Drawer({ onClose, ...menu }: { current: Route["page"]; web: boolean; onClose: () => void }) {
  const box = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    if (!box.current!.open) box.current!.showModal?.();
  }, []);
  const close = () => leave(box.current, { transform: "translateX(-100%)" }, onClose);
  return (
    <dialog
      ref={box}
      aria-label="Menu"
      onCancel={(event) => {
        event.preventDefault();
        close();
      }}
      onClick={(event) => event.target === box.current && close()}
      className="step-back h-dvh max-h-none w-68 border-r border-rule bg-sheet shadow-pop lg:hidden"
    >
      <Nav {...menu} full button="Close the menu" onFold={close} onGo={onClose} />
    </dialog>
  );
}

/** What stays around every page: the menu, and where you are. */
export default function Shell({ route, web, children }: Props) {
  // Where there is little room, the menu starts small. After that it stays as the person wants it.
  const [full, setFull] = useKept("menu-full", window.innerWidth >= 1200);
  const [drawer, setDrawer] = useState(false);
  const from = useFrom(route);
  const here = route.page === "new" ? "new" : from.page;
  useReadAhead();
  useEffect(() => {
    const press = (event: KeyboardEvent) => {
      if (event.key.toLowerCase() !== "b" || !(event.ctrlKey || event.metaKey) || event.shiftKey || event.altKey) return;
      event.preventDefault();
      setFull(!full);
    };
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  }, [full]);
  return (
    <div className="lg:flex print:block">
      {/* The words of a small menu are cut off at its edge. Otherwise they would lie over the page, unseen, and catch its clicks. */}
      <div
        className={`sticky top-0 z-30 hidden h-screen shrink-0 overflow-x-clip border-r border-rule bg-sheet transition-[width] duration-200 ease-settle lg:block print:hidden ${full ? "w-60" : "w-16"}`}
      >
        <Nav current={here} web={web} full={full} button={full ? "Make the menu small (Ctrl+B)" : "Show the whole menu (Ctrl+B)"} onFold={() => setFull(!full)} />
      </div>
      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-20 flex h-(--bar) items-center gap-1 border-b border-rule bg-sheet px-2 sm:px-3 print:hidden">
          <div className="lg:hidden">
            <IconButton icon="unfold" label="Menu" aria-expanded={drawer} onClick={() => setDrawer(true)} />
          </div>
          {!full && <a href="#/" aria-label="Software factory" className="hidden rounded-lg p-1.5 lg:block"><Barrier size={24} /></a>}
          <Crumbs route={route} from={from} />
        </header>
        <main className="@container/main">{children}</main>
      </div>
      {drawer && <Drawer current={here} web={web} onClose={() => setDrawer(false)} />}
    </div>
  );
}
