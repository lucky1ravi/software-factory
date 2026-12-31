import { useEffect, useState, type ButtonHTMLAttributes, type ReactNode } from "react";
import { ICONS, type IconName } from "./icons";

export type Tone = "good" | "warn" | "bad" | "main" | "";

export function Icon({ name, size = 19, color }: { name: IconName; size?: number; color?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      style={color ? { color } : undefined}
      aria-hidden="true"
    >
      <path d={ICONS[name]} />
    </svg>
  );
}

interface ActionProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  look?: "main" | "danger" | "quiet" | "";
  icon?: IconName;
  small?: boolean;
}

/** A button. The most important one of a page has look="main", and there is only one. */
export function Action({ look = "", icon, small, type = "button", children, ...rest }: ActionProps) {
  return (
    // With the key, "Keep editing" never turns into "Save" during its own click, which would then save.
    <button key={type} type={type} {...rest} className={`k-btn ${look} ${small ? "small" : ""}`}>
      {icon && <Icon name={icon} size={17} />}
      {children}
    </button>
  );
}

const LONG_MS = 10_000;

/** Stands where something is still missing. After ten seconds it says that it takes long. */
export function Waiting() {
  const [long, setLong] = useState(false);
  useEffect(() => {
    const timer = window.setTimeout(() => setLong(true), LONG_MS);
    return () => window.clearTimeout(timer);
  }, []);
  return (
    <p role="status" className="k-quiet">
      Loading…{long && " This takes longer than usual."}
    </p>
  );
}

/** A state, always with its word: a colour alone tells some people nothing. */
export function Badge({ tone = "", children }: { tone?: Tone; children: ReactNode }) {
  return <span className={`k-badge ${tone}`}>{children}</span>;
}

const HUES = [225, 160, 35, 285, 340, 200, 95, 15];

interface FaceProps {
  name: string;
  photo?: string;
  size?: "" | "s" | "l" | "xl";
}

/** The photo of a person, or the first letters of the name in a colour that stays the same. */
export function Face({ name, photo, size = "" }: FaceProps) {
  const [broken, setBroken] = useState("");
  if (photo && photo !== broken) {
    return <img className={`k-face ${size}`} src={photo} alt="" onError={() => setBroken(photo)} />;
  }
  const hue = HUES[[...name].reduce((sum, sign) => sum + (sign.codePointAt(0) ?? 0), 0) % HUES.length];
  const words = name.split(/[ .@_-]+/).filter(Boolean).slice(0, 2);
  // A letter may take two places in a text, so it's taken as a whole.
  const letters = words.map((word) => [...word][0]?.toLocaleUpperCase()).join("");
  return (
    <span
      className={`k-face ${size}`}
      style={{ color: `hsl(${hue} 62% 30%)`, background: `hsl(${hue} 66% 90%)` }}
      aria-hidden="true"
    >
      {letters}
    </span>
  );
}

interface PersonProps {
  name: string;
  /** What this person did, right after the name. The letters and their colour come only from the name. */
  did?: string;
  line?: string;
  photo?: string;
}

export function Person({ name, did, line, photo }: PersonProps) {
  return (
    <span className="k-person">
      <Face name={name} photo={photo} />
      <span>
        {did ? `${name} ${did}` : name}
        {line && <small>{line}</small>}
      </span>
    </span>
  );
}

interface HeadProps {
  title: string;
  text?: ReactNode;
  /** The pages above this one, each with its address. */
  path?: [title: string, href: string][];
  /** Beside the title, such as the state. */
  after?: ReactNode;
  children?: ReactNode;
}

/** The top of every page. The children are its actions. */
export function Head({ title, text, path, after, children }: HeadProps) {
  return (
    <header className="k-head">
      <div>
        {path && (
          <nav className="k-crumbs" aria-label="Breadcrumb">
            {path.map(([name, href]) => (
              <span key={href} style={{ display: "contents" }}>
                <a href={href}>{name}</a>
                <Icon name="right" size={13} />
              </span>
            ))}
            <span className="words" aria-current="page">
              {title}
            </span>
          </nav>
        )}
        <h1>
          {title}
          {after && <> {after}</>}
        </h1>
        {text && <p>{text}</p>}
      </div>
      {children && <div className="k-acts">{children}</div>}
    </header>
  );
}

/** Facts below each other. Text that somebody typed keeps its lines. */
export function Facts({ rows }: { rows: [title: string, value: ReactNode][] }) {
  return (
    <dl className="k-facts">
      {rows.map(([title, value]) => (
        <div key={title}>
          <dt>{title}</dt>
          <dd style={typeof value === "string" ? { whiteSpace: "pre-line" } : undefined}>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

interface Due {
  id: string | number;
  icon: IconName;
  tone?: "good" | "warn" | "bad" | "main";
  title: string;
  text?: ReactNode;
  /** What to do about it, such as one small button. */
  acts?: ReactNode;
}

/** What needs this person now, the most urgent first. It goes in a <Card flush>. */
export function Todo({ rows }: { rows: Due[] }) {
  return (
    <ul className="k-todo">
      {rows.map(({ id, icon, tone = "", title, text, acts }) => (
        <li key={id}>
          <span className={`k-pic ${tone}`}>
            <Icon name={icon} />
          </span>
          <div>
            <b>{title}</b>
            {text && <small>{text}</small>}
          </div>
          {acts}
        </li>
      ))}
    </ul>
  );
}

interface NoteProps {
  tone?: "warn" | "bad" | "";
  icon?: IconName;
  title?: string;
  children: ReactNode;
  acts?: ReactNode;
}

/** A message on the page. A bad one is read out at once to people with a screen reader. */
export function Note({ tone = "", icon, title, children, acts }: NoteProps) {
  return (
    <div className={`k-note ${tone}`} role={tone === "bad" ? "alert" : "status"}>
      <Icon name={icon ?? (tone ? "warning" : "info")} />
      <div>
        {title && <b>{title} </b>}
        {children}
      </div>
      {acts}
    </div>
  );
}

interface EmptyProps {
  icon?: IconName;
  title: string;
  text?: string;
  children?: ReactNode;
}

/** A place with nothing in it says what will be here, and how to begin. */
export function Empty({ icon = "inbox", title, text, children }: EmptyProps) {
  return (
    <div className="k-empty">
      <span className="k-pic main">
        <Icon name={icon} size={26} />
      </span>
      <b>{title}</b>
      {text && <p>{text}</p>}
      {children}
    </div>
  );
}
