import { useEffect, useRef, useState, type ReactNode } from "react";

import { useReadAhead } from "../api/queries";
import type { Route } from "../router";
import { useKept } from "../useKept";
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
function Drawer({ onClose, children }: { onClose: () => void; children: (close: () => void) => ReactNode }) {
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
      <div className="absolute top-1.5 right-2"><IconButton icon="close" label="Close the menu" onClick={close} /></div>
      {children(onClose)}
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
      <div
        className={`sticky top-0 z-30 hidden h-screen shrink-0 border-r border-rule bg-sheet transition-[width] duration-200 ease-settle lg:block print:hidden ${full ? "w-60" : "w-16"}`}
      >
        <Nav current={here} web={web} full={full} />
      </div>
      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-20 flex h-(--bar) items-center gap-1 border-b border-rule bg-sheet px-2 sm:px-3 print:hidden">
          <div className="hidden lg:block">
            <IconButton icon="panel" label={full ? "Make the menu small (Ctrl+B)" : "Show the whole menu (Ctrl+B)"} aria-expanded={full} onClick={() => setFull(!full)} />
          </div>
          <div className="lg:hidden">
            <IconButton icon="panel" label="Menu" aria-expanded={drawer} onClick={() => setDrawer(true)} />
          </div>
          <Crumbs route={route} from={from} />
        </header>
        <main className="@container/main">{children}</main>
      </div>
      {drawer && <Drawer onClose={() => setDrawer(false)}>{(close) => <Nav current={here} web={web} full onGo={close} />}</Drawer>}
    </div>
  );
}
