import { useEffect, useId, useRef, useState, type FormEvent, type ReactNode } from "react";
import { Over } from "./Kit";
import { Action, Note } from "./parts";

export type Values = Record<string, string>;

/** What a refused save may carry: what is wrong at which field, and how the thing is now. */
export interface Refusal extends Error {
  fields?: Values;
  current?: unknown;
}

export interface Field {
  name: string;
  title: string;
  type?: "text" | "email" | "password" | "date" | "number" | "long" | "select";
  hint?: string;
  /** May stay empty. */
  free?: boolean;
  options?: [value: string, title: string][];
  /** So many characters at most. Otherwise 200, and without a limit in a "long" one. */
  most?: number;
  /** Why it can't be changed, or nothing. */
  locked?: string;
  autoComplete?: string;
  /** What is wrong with this entry, in words that say what to do. */
  check?: (value: string) => string | undefined;
}

interface Props {
  title: string;
  text?: ReactNode;
  fields: Field[];
  values?: Values;
  save: string;
  /** Saves. What the server refuses is shown at the field that it names. */
  onSave: (values: Values) => Promise<unknown>;
  onDone: () => void;
  onClose: () => void;
  /**
   * When somebody else changed the same thing meanwhile: what the server has now, by the
   * names of the fields. Called with "mine", the next try overwrites it, because the person
   * has seen it and wants that. Needed for everything that has a version.
   */
  onMine?: (current: unknown) => void;
}

const LONGEST = 200;

/** As it stands in a field. The server's `null` is an empty one. */
const typed = (value: unknown) => String(value ?? "");
/** The server leaves out spaces at the end, and nobody means anything by them. */
const same = (one: unknown, other: unknown) => typed(one).trim() === typed(other).trim();

const named = (field: Field, value: string) =>
  field.options?.find(([option]) => option === value)?.[1] ?? (value || "empty");

/** What is wrong with an entry, before the server sees it. */
function fault(field: Field, value: string, form: HTMLFormElement | null): string | undefined {
  const input = form?.elements.namedItem(field.name);
  // The browser gives no value for "12 kg" as a number, or for a date without its year.
  if (input instanceof HTMLInputElement && input.validity.badInput) {
    return field.type === "date" ? "Write the whole date." : "Write a number, such as 1200.";
  }
  if (!value.trim()) {
    return field.free ? undefined : `${field.title} is missing.`;
  }
  const most = field.most ?? (field.type === "long" ? Infinity : LONGEST);
  // Not cut by the browser: whoever pastes a long text would never know.
  return value.length > most
    ? `Use at most ${most.toLocaleString()} characters. These are ${value.length.toLocaleString()}.`
    : field.check?.(value);
}

/**
 * While something is typed, "Back" asks instead of leaving the page. For that, the page stands
 * in the browser's history twice. It stays there twice, so one "Back" later does nothing:
 * taking it out again could undo a step to another page.
 */
function useBack(isHeld: boolean, onBack: () => void) {
  const ask = useRef(onBack);
  ask.current = onBack;
  useEffect(() => {
    if (!isHeld) {
      return undefined;
    }
    const twice = () => {
      const state = window.history.state as { twice?: boolean } | null;
      if (!state?.twice) {
        window.history.pushState({ ...state, twice: true }, "");
      }
    };
    const back = () => {
      twice();
      ask.current();
    };
    twice();
    window.addEventListener("popstate", back);
    return () => window.removeEventListener("popstate", back);
  }, [isHeld]);
}

/**
 * A form at the side of the page. Typed text is never lost without a question, a double click
 * saves once, and a failure leaves everything as it was typed.
 */
export function FormPanel(props: Props) {
  const { title, text, fields, save, onSave, onDone, onClose, onMine } = props;
  const [first] = useState<Values>(() => ({
    ...Object.fromEntries(fields.map((f) => [f.name, f.options?.[0]?.[0] ?? ""])),
    ...props.values,
  }));
  const [values, setValues] = useState(first);
  const [wrong, setWrong] = useState<Values>({});
  const [problem, setProblem] = useState<Refusal | null>(null);
  const [tries, setTries] = useState(0);
  const [asked, setAsked] = useState(false);
  const [busy, setBusy] = useState(false);
  const running = useRef(false);
  const form = useRef<HTMLFormElement>(null);
  /** Where the person was typing when the question came. */
  const place = useRef<HTMLElement>(null);
  const id = useId();
  const changed = fields.some((f) => values[f.name] !== first[f.name]);

  // Closing the tab with typed text: the browser asks in its own words.
  useEffect(() => {
    if (!changed) {
      return undefined;
    }
    const hold = (event: BeforeUnloadEvent) => event.preventDefault();
    window.addEventListener("beforeunload", hold);
    return () => window.removeEventListener("beforeunload", hold);
  }, [changed]);
  // The first wrong field gets the keyboard, also when it's further up.
  useEffect(() => {
    form.current?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus();
  }, [tries]);

  const ask = () => {
    if (running.current || asked) {
      return;
    }
    const now = document.activeElement;
    place.current = now instanceof HTMLElement && form.current?.contains(now) ? now : null;
    setAsked(true);
  };
  useBack(changed, ask);
  // Only "Leave" throws typed text away, so a double click or Escape held down can't.
  const leave = () => {
    if (changed) {
      ask();
    } else if (!busy) {
      onClose();
    }
  };
  const check = () => {
    const found: Values = {};
    for (const field of fields.filter((f) => !f.locked)) {
      const why = fault(field, values[field.name] ?? "", form.current);
      if (why) {
        found[field.name] = why;
      }
    }
    setWrong(found);
    setTries((n) => n + 1);
    return Object.keys(found).length === 0;
  };
  const submit = async (event: FormEvent) => {
    event.preventDefault();
    // The state of the button comes a moment late for a double click. This doesn't.
    if (running.current || !check()) {
      return;
    }
    running.current = true;
    setBusy(true);
    setAsked(false);
    setProblem(null);
    try {
      await onSave(values);
      onDone();
    } catch (error) {
      const now = (error as Refusal).current as Record<string, unknown> | undefined;
      // The try before did arrive, only its answer didn't: everything is as it was typed.
      if (now && fields.every((f) => f.name in now && same(now[f.name], values[f.name]))) {
        onDone();
        return;
      }
      const told = (error as Refusal).fields ?? {};
      const here = Object.fromEntries(Object.entries(told).filter(([n]) => fields.some((f) => f.name === n)));
      setWrong(here);
      setTries((n) => n + 1);
      // Said at the field already, so it isn't said twice.
      setProblem(Object.keys(here).length ? null : error instanceof Error ? error : new Error(String(error)));
    } finally {
      running.current = false;
      setBusy(false);
    }
  };
  const current = onMine && (problem?.current as Record<string, unknown> | undefined);
  const theirs = fields.filter((f) => current && f.name in current);
  const foot = asked ? (
    <>
      <span role="alert" style={{ flex: 1, alignSelf: "center" }}>
        Leave without saving?
      </span>
      <Action
        onClick={() => {
          setAsked(false);
          place.current?.focus();
        }}
        autoFocus
      >
        Keep editing
      </Action>
      <Action look="danger" onClick={onClose}>
        Leave
      </Action>
    </>
  ) : (
    <>
      <Action onClick={leave} disabled={busy}>
        Cancel
      </Action>
      <Action look="main" type="submit" form={id} disabled={busy}>
        {busy ? "Saving…" : save}
      </Action>
    </>
  );
  return (
    <Over panel title={title} text={text} onClose={leave} foot={foot}>
      <form ref={form} id={id} className="k-form" onSubmit={(event) => void submit(event)} noValidate>
        {problem && !current && <Note tone="bad">{problem.message}</Note>}
        {current && (
          <Changed
            message={problem?.message ?? ""}
            lines={theirs
              .filter((f) => !same(current[f.name], values[f.name]))
              .map((f) => `${f.title}: ${named(f, typed(current[f.name]))}`)}
            onTheirs={() => {
              onMine(current);
              setValues({ ...values, ...Object.fromEntries(theirs.map((f) => [f.name, typed(current[f.name])])) });
              setProblem(null);
            }}
            onMine={() => {
              onMine(current);
              setProblem(null);
            }}
          />
        )}
        {fields.map((field) => (
          <One
            key={field.name}
            id={`${id}-${field.name}`}
            field={field}
            value={values[field.name] ?? ""}
            wrong={wrong[field.name] || undefined}
            onChange={(value) => {
              // What is typed now wouldn't be saved any more, so it isn't taken.
              if (running.current) {
                return;
              }
              setValues({ ...values, [field.name]: value });
              setWrong({ ...wrong, [field.name]: "" });
              setAsked(false);
            }}
          />
        ))}
      </form>
    </Over>
  );
}

interface ChangedProps {
  message: string;
  lines: string[];
  onTheirs: () => void;
  onMine: () => void;
}

function Changed({ message, lines, onTheirs, onMine }: ChangedProps) {
  return (
    <Note tone="warn" title={message}>
      {lines.length > 0 && (
        <>
          It says now:
          <ul className="k-says" style={{ margin: "6px 0 10px" }}>
            {lines.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </>
      )}
      <div className="k-acts">
        <Action small onClick={onMine}>
          Keep what I typed
        </Action>
        <Action small onClick={onTheirs}>
          Take the new version
        </Action>
      </div>
    </Note>
  );
}

interface OneProps {
  id: string;
  field: Field;
  value: string;
  wrong?: string;
  onChange: (value: string) => void;
}

function One({ id, field, value, wrong, onChange }: OneProps) {
  const hint = field.locked ?? field.hint;
  const usual = {
    id,
    name: field.name,
    value,
    disabled: !!field.locked,
    "aria-invalid": wrong ? true : undefined,
    "aria-describedby": wrong ? `${id}-wrong` : hint ? `${id}-hint` : undefined,
    onChange: (event: { target: { value: string } }) => onChange(event.target.value),
  };
  return (
    <div className={`k-field ${wrong ? "wrong" : ""}`}>
      <label htmlFor={id}>
        {field.title}
        {field.free && (
          <span className="k-quiet" style={{ fontWeight: 400 }}>
            {" "}
            (optional)
          </span>
        )}
      </label>
      {field.type === "select" ? (
        <select {...usual}>
          {field.options?.map(([option, title]) => (
            <option key={option} value={option}>
              {title}
            </option>
          ))}
        </select>
      ) : field.type === "long" ? (
        <textarea {...usual} />
      ) : (
        <input
          {...usual}
          className="k-in-text"
          type={field.type ?? "text"}
          // Scrolling on over a number that was just typed would change it.
          onWheel={field.type === "number" ? (event) => event.currentTarget.blur() : undefined}
          autoComplete={field.autoComplete ?? "off"}
        />
      )}
      {hint && <small id={`${id}-hint`}>{hint}</small>}
      {wrong && (
        <span className="err" id={`${id}-wrong`} role="alert">
          {wrong}
        </span>
      )}
    </div>
  );
}
