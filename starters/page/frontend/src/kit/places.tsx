import { Fragment, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import type { IconName } from "./icons";
import { useCover } from "./Kit";
import { Icon } from "./parts";

export interface Place {
  /** The page's address after the #, such as /team. */
  to: string;
  title: string;
  icon: IconName;
  /** Addresses that start like this belong to the page too, such as /things for one thing. */
  under?: string;
  /** The heading above pages that belong together. They stand one after the other. */
  group?: string;
  /** How many wait there, such as open requests. `hot` is for what somebody should look at soon. */
  count?: number;
  hot?: boolean;
  /** One of the three to five pages at the bottom of a phone. If no page says so, the first five are there. */
  phone?: boolean;
}

const PHONE = "(max-width: 820px)";
const MOST_BELOW = 5;

export function usePhone(): boolean {
  const ask = () => window.matchMedia?.(PHONE).matches ?? false;
  const [phone, setPhone] = useState(ask);
  useEffect(() => {
    const list = window.matchMedia?.(PHONE);
    const look = () => setPhone(ask());
    list?.addEventListener("change", look);
    return () => list?.removeEventListener("change", look);
  }, []);
  return phone;
}

const isHere = (place: Place, now: string) =>
  now === place.to ||
  (place.to !== "/" && now.startsWith(`${place.to}/`)) ||
  (!!place.under && now.startsWith(`${place.under}/`));

/** For a link: whether the person is on this page. */
export const current = (place: Place, now: string) => (isHere(place, now) ? "page" : undefined);

interface LinksProps {
  places: Place[];
  now: string;
  /** Only the pictures are seen. The name is then said under the mouse. */
  slim?: boolean;
}

/** All pages below each other, in their groups. */
export function Links({ places, now, slim }: LinksProps) {
  return places.map((place, n) => (
    <Fragment key={place.to}>
      {place.group && place.group !== places[n - 1]?.group && <h2>{place.group}</h2>}
      <a href={`#${place.to}`} aria-current={current(place, now)} title={slim ? place.title : undefined}>
        <Icon name={place.icon} />
        <span>{place.title}</span>
        {!!place.count && <i className={place.hot ? "hot" : ""}>{place.count.toLocaleString()}</i>}
      </a>
    </Fragment>
  ));
}

const below = (places: Place[]) => {
  const chosen = places.filter((place) => place.phone);
  return (chosen.length ? chosen : places).slice(0, MOST_BELOW);
};

/** The main pages at the bottom of a phone, within reach of the thumb. */
export function PhoneBar({ places, now }: LinksProps) {
  return (
    <nav className="k-tabs-phone" aria-label="Main menu">
      {below(places).map((place) => (
        <a key={place.to} href={`#${place.to}`} aria-current={current(place, now)}>
          <Icon name={place.icon} size={21} />
          {place.title}
        </a>
      ))}
    </nav>
  );
}

/** The button for all pages on a phone. It's only there when the bottom hasn't room for them. */
export function PhoneMenu({ places, now }: LinksProps) {
  const [open, setOpen] = useState(false);
  if (below(places).length === places.length) {
    return null;
  }
  return (
    <>
      <button
        type="button"
        className="k-round"
        aria-label="All pages"
        aria-expanded={open}
        onClick={() => setOpen(true)}
      >
        <Icon name="menu" />
      </button>
      {open && <AllPages places={places} now={now} onClose={() => setOpen(false)} />}
    </>
  );
}

function AllPages({ places, now, onClose }: LinksProps & { onClose: () => void }) {
  const box = useRef<HTMLElement>(null);
  const layer = useCover(box, "a[aria-current]");
  return (
    layer &&
    createPortal(
      <>
        <div className="k-shade" onClick={onClose} />
        <nav
          ref={box}
          className="k-side out"
          aria-label="All pages"
          tabIndex={-1}
          onClick={(event) => event.target instanceof Element && event.target.closest("a") && onClose()}
          onKeyDown={(event) => event.key === "Escape" && onClose()}
        >
          <Links places={places} now={now} />
        </nav>
      </>,
      layer,
    )
  );
}
