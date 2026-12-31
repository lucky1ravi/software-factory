import type { ReactNode } from "react";
import { Logo } from "./Frame";
import { current, PhoneBar, PhoneMenu, usePhone, type Place } from "./places";

interface Props {
  product: string;
  /** The picture beside the name. Without one it's the name's first letter. */
  sign?: ReactNode;
  places: Place[];
  /** The address after the # where the visitor is now. */
  now: string;
  /** At the top right, such as "Sign in". */
  top?: ReactNode;
  /** At the end of every page: who runs it, the address, the rules. */
  foot: ReactNode;
  children: ReactNode;
}

/** The frame around the pages of a website for visitors: the menu at the top and a foot. For daily work, take <Frame>. */
export function Site({ product, sign, places, now, top, foot, children }: Props) {
  const phone = usePhone();
  return (
    <>
      <div className="k-frame site">
        <div className="k-column">
          <div className="k-scroll" key={now}>
            <header className="k-site">
              <div>
                {phone && <PhoneMenu places={places} now={now} />}
                <Logo product={product} sign={sign} />
                {!phone && (
                  <nav aria-label="Main menu">
                    {places.map((place) => (
                      <a key={place.to} href={`#${place.to}`} aria-current={current(place, now)}>
                        {place.title}
                      </a>
                    ))}
                  </nav>
                )}
                {top}
              </div>
            </header>
            <main className="k-main">{children}</main>
            <footer className="k-end">
              <div>{foot}</div>
            </footer>
          </div>
        </div>
      </div>
      {phone && places.length > 1 && <PhoneBar places={places} now={now} />}
    </>
  );
}
