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
   * has seen it and wants that.
   */
  onMine?: (current: unknown) => void;
}

const named = (field: Field, value: string) =>
  field.options?.find(([option]) => option === value)?.[1] ?? (value || "empty");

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

  const leave = () => {
    if (busy) {
      return;
    }
    if (changed && !asked) {
      setAsked(true);
    } else {
      onClose();
    }
  };
  const check = () => {
    const found: Values = {};
    for (const field of fields.filter((f) => !f.locked)) {
      const value = values[field.name] ?? "";
      const why = value.trim() ? field.check?.(value) : field.free ? undefined : `${field.title} is missing.`;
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
  const current = problem?.current as Values | undefined;
  const foot = asked ? (
    <>
      <span role="alert" style={{ flex: 1, alignSelf: "center" }}>
        Leave without saving?
      </span>
      <Action onClick={() => setAsked(false)} autoFocus>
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
        {current && onMine && (
          <Changed
            message={problem?.message ?? ""}
            lines={fields
              .filter((f) => current[f.name] !== undefined && current[f.name] !== values[f.name])
              .map((f) => `${f.title}: ${named(f, String(current[f.name]))}`)}
            onTheirs={() => {
              onMine(current);
              const theirs = fields.filter((f) => current[f.name] !== undefined);
              setValues({ ...values, ...Object.fromEntries(theirs.map((f) => [f.name, String(current[f.name])])) });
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
        <textarea {...usual} maxLength={field.most} />
      ) : (
        <input
          {...usual}
          className="k-in-text"
          type={field.type ?? "text"}
          maxLength={field.most ?? 200}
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
