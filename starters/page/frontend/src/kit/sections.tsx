import { useState, type ReactNode } from "react";
import type { IconName } from "./icons";
import { useKit } from "./Kit";
import { Facts, Icon } from "./parts";

interface Part {
  id: string;
  title: string;
  /** Its address, such as #/equipment/7/history. So "Back" and a link that somebody sends work. */
  to: string;
}

interface TabsProps {
  label?: string;
  items: (Part & { count?: number })[];
  /** The id of the one that is open. */
  now: string;
}

/** The parts of one page, such as "Details" and "History", below its Head. */
export function Tabs({ label = "Parts of this page", items, now }: TabsProps) {
  return (
    <nav className="k-tabs" aria-label={label}>
      {items.map(({ id, title, to, count }) => (
        <a key={id} href={to} aria-current={id === now ? "page" : undefined}>
          {title}
          {count !== undefined && <i>{count.toLocaleString()}</i>}
        </a>
      ))}
    </nav>
  );
}

interface SectionsProps {
  label?: string;
  items: (Part & { icon: IconName })[];
  now: string;
  /** The boxes of the topic that is open. */
  children: ReactNode;
}

/** A page with a menu of topics at its side, such as the settings. */
export function Sections({ label = "Topics", items, now, children }: SectionsProps) {
  return (
    <div className="k-sections">
      <nav className="k-card" aria-label={label}>
        {items.map(({ id, icon, title, to }) => (
          <a key={id} href={to} aria-current={id === now ? "page" : undefined}>
            <Icon name={icon} />
            {title}
          </a>
        ))}
      </nav>
      <div>{children}</div>
    </div>
  );
}

/** Lines below each other in a box, each a <Row>. */
export function Rows({ children }: { children: ReactNode }) {
  return <div className="k-rows">{children}</div>;
}

interface RowProps {
  icon?: IconName;
  title: string;
  text?: ReactNode;
  /** At its end, such as a button or a Toggle. */
  children?: ReactNode;
}

export function Row({ icon, title, text, children }: RowProps) {
  return (
    <div>
      {icon && (
        <span className="k-pic main">
          <Icon name={icon} />
        </span>
      )}
      <div className="grow">
        <b>{title}</b>
        {text && <p>{text}</p>}
      </div>
      {children}
    </div>
  );
}

interface ToggleProps {
  on: boolean;
  /** What is switched on or off, for people who only hear the page. */
  label: string;
  /** Saves it. Let its promise end when `on` is up to date, so that the switch doesn't jump. */
  onChange: (on: boolean) => unknown;
}

/** A switch that saves at once. When that fails, it goes back, and the person is told. */
export function Toggle({ on, label, onChange }: ToggleProps) {
  const { attempt } = useKit();
  const [next, setNext] = useState<boolean | null>(null);
  const saving = next !== null;
  const flip = async () => {
    setNext(!on);
    await attempt(() => onChange(!on));
    setNext(null);
  };
  return (
    <button
      type="button"
      className="k-switch"
      role="switch"
      aria-checked={next ?? on}
      aria-label={label}
      // Not "disabled": the keyboard would lose its place.
      aria-disabled={saving}
      onClick={() => !saving && void flip()}
    />
  );
}

interface PickProps<T extends string> {
  label: string;
  options: [value: T, title: string][];
  value: T;
  onChange: (value: T) => void;
}

/** One of a few, such as "30 days" or "12 months". */
export function Pick<T extends string>({ label, options, value, onChange }: PickProps<T>) {
  return (
    <div className="k-pick" role="group" aria-label={label}>
      {options.map(([one, title]) => (
        <button key={one} type="button" aria-pressed={one === value} onClick={() => onChange(one)}>
          {title}
        </button>
      ))}
    </div>
  );
}

interface OfferProps {
  title: string;
  /** With its currency, such as "₹499". */
  price: string;
  /** Such as "a month". */
  per?: string;
  text?: string;
  /** The one that suits most people. Only one has it. */
  best?: boolean;
  facts?: [title: string, value: ReactNode][];
  /** What people get. */
  gets?: string[];
  /** The button that takes it. */
  children?: ReactNode;
}

/** One plan with its price. Put them beside each other in a <div className="k-offers">. */
export function Offer({ title, price, per, text, best, facts, gets, children }: OfferProps) {
  return (
    <section className={`k-offer ${best ? "star" : ""}`} aria-label={title}>
      {/* On the upper edge of the box, so that every name keeps its own line. */}
      {best && (
        <span className="k-best">
          <Icon name="star" size={14} />
          Recommended
        </span>
      )}
      <header>
        <h2>{title}</h2>
      </header>
      <p className="k-price">
        <b>{price}</b> {per}
      </p>
      {text && <p className="k-soft">{text}</p>}
      {facts && <Facts rows={facts} />}
      {gets && (
        <ul className="k-gets">
          {gets.map((one) => (
            <li key={one}>
              <Icon name="check" size={16} />
              {one}
            </li>
          ))}
        </ul>
      )}
      {children}
    </section>
  );
}
