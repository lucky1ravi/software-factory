import { useEffect, useState, type ReactNode } from "react";
import { Icon } from "./parts";
import { Links, PhoneBar, PhoneMenu, usePhone, type Place } from "./places";

export type { Place };

interface Props {
  product: string;
  /** The picture beside the name. Without one it's the name's first letter. */
  sign?: ReactNode;
  /** Below the product's name, such as the name of the company. */
  line?: string;
  /** The items of the menu. With only one page there is no menu. */
  places: Place[];
  /** The address after the # where the person is now. */
  now: string;
  /** At the top left: a <Finder>, if the product has a search over everything. */
  find?: ReactNode;
  /** At the top right, such as the bell and the account. */
  top?: ReactNode;
  /** At the end of the menu, such as how much of a plan is used. A phone doesn't show it. */
  foot?: ReactNode;
  /** A dark menu. */
  dark?: boolean;
  children: ReactNode;
}

const FOLDED = "menu-folded";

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

interface LogoProps extends Pick<Props, "product" | "sign" | "line"> {
  /** Without its sign, where that stands beside it already. */
  bare?: boolean;
}

/** The product's sign and name. */
export function Logo({ product, sign, line, bare }: LogoProps) {
  return (
    <div className="k-logo">
      {!bare && <span className="k-mark">{sign ?? [...product][0]}</span>}
      <div>
        {product}
        {line && <small>{line}</small>}
      </div>
    </div>
  );
}

/** The frame around the pages of an app for daily work: the menu at the side, on a phone at the bottom, and the top. */
export function Frame({ product, sign, line, places, now, find, top, foot, dark, children }: Props) {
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
  return (
    <>
      <div className={`k-frame ${folds && folded ? "slim" : ""}`} style={several ? undefined : { gridTemplateColumns: "1fr" }}>
        {folds && (
          <nav className={`k-side ${dark ? "dark" : ""}`} aria-label="Main menu">
            <Logo product={product} sign={sign} line={line} />
            <Links places={places} now={now} slim={folded} />
            {foot && <div className="k-foot">{foot}</div>}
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
              <>
                {several && <PhoneMenu places={places} now={now} />}
                {/* A phone hasn't room for the name beside the search. */}
                {!(phone && find) && <Logo product={product} sign={sign} bare={several} />}
              </>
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
      {several && phone && <PhoneBar places={places} now={now} />}
    </>
  );
}
