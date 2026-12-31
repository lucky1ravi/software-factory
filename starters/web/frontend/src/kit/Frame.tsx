import { useEffect, useState, type ReactNode } from "react";
import type { IconName } from "./icons";
import { Icon } from "./parts";

export interface Place {
  /** The page's address after the #, such as /team. */
  to: string;
  title: string;
  icon: IconName;
  /** Addresses that start like this belong to the page too, such as /things for one thing. */
  under?: string;
}

interface Props {
  product: string;
  /** The items of the menu. With only one page there is no menu. */
  places: Place[];
  /** The address after the # where the person is now. */
  now: string;
  /** At the top left: a <Finder>, if the product has a search over everything. */
  find?: ReactNode;
  /** At the top right, such as the bell and the account. */
  top?: ReactNode;
  children: ReactNode;
}

const PHONE = "(max-width: 820px)";
const FOLDED = "menu-folded";

function usePhone(): boolean {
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

/** A browser may refuse to keep anything. Then the menu is simply open the next time. */
function remembered(): boolean {
  try {
    return localStorage.getItem(FOLDED) === "yes";
  } catch {
    return false;
  }
}

function remember(folded: boolean) {
  try {
    localStorage.setItem(FOLDED, folded ? "yes" : "no");
  } catch {
    // Nothing is lost but the wish.
  }
}

const isHere = (place: Place, now: string) =>
  now === place.to ||
  (place.to !== "/" && now.startsWith(`${place.to}/`)) ||
  (!!place.under && now.startsWith(`${place.under}/`));

/** The frame around all pages: the menu at the side, on a phone at the bottom, and the top. */
export function Frame({ product, places, now, find, top, children }: Props) {
  const phone = usePhone();
  const [folded, setFolded] = useState(remembered);
  const several = places.length > 1;
  const folds = several && !phone;
  const fold = () => {
    setFolded(!folded);
    remember(!folded);
  };
  useEffect(() => {
    const press = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "b" && folds) {
        event.preventDefault();
        fold();
      }
    };
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  });
  const words = `${folded ? "Show" : "Hide"} the menu`;
  const links = places.map((place) => (
    <a
      key={place.to}
      href={`#${place.to}`}
      aria-current={isHere(place, now) ? "page" : undefined}
      title={folded && !phone ? place.title : undefined}
    >
      <Icon name={place.icon} size={phone ? 21 : 19} />
      {phone ? place.title : <span>{place.title}</span>}
    </a>
  ));
  const mark = <span className="k-mark">{[...product][0]}</span>;
  return (
    <>
      <div className={`k-frame ${folded ? "slim" : ""}`} style={several ? undefined : { gridTemplateColumns: "1fr" }}>
        {folds && (
          <nav className="k-side" aria-label="Main menu">
            <div className="k-logo">
              {mark}
              <div>{product}</div>
            </div>
            {links}
          </nav>
        )}
        <div className="k-column">
          <header className="k-top">
            {folds ? (
              <button
                type="button"
                className="k-round"
                onClick={fold}
                aria-label={words}
                aria-expanded={!folded}
                title={`${words} (Ctrl B)`}
              >
                <Icon name="panel" />
              </button>
            ) : (
              <div className="k-logo" style={{ padding: 0 }}>
                {!several && mark}
                <div>{product}</div>
              </div>
            )}
            {find}
            <span style={{ flex: 1 }} />
            {top}
          </header>
          {/* Another page starts at its top. */}
          <div className="k-scroll" key={now}>
            <main className="k-main">{children}</main>
          </div>
        </div>
      </div>
      {several && phone && (
        <nav className="k-tabs-phone" aria-label="Main menu">
          {links}
        </nav>
      )}
    </>
  );
}
