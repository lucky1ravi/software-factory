import { useState, type ReactNode } from "react";

import Icon from "../../components/Icon";

interface Props {
  /** What this is about, for people who can't see where the field stands. */
  about: string;
  value: string | undefined;
  /** It is a remark about a point, and not another value for it. */
  remark?: boolean;
  onChange: (value: string | undefined) => void;
  /** What can be changed. */
  children: ReactNode;
}

/** Keeps something as it is, until a person wants it different. */
export default function ChangeField({ about, value, remark = false, onChange, children }: Props) {
  const open = value !== undefined;
  // The focus belongs in the field when a person just asked for it, and never when the
  // field is only drawn again, such as during a search.
  const [asked, setAsked] = useState(false);
  const press = () => {
    setAsked(!open);
    onChange(open ? undefined : "");
  };
  const words = remark
    ? { label: "What should happen", hint: "What should happen?", button: open ? "Take it back" : "Say what should happen" }
    : { label: "What it should be instead", hint: "What should it be?", button: open ? "Keep as it was" : "Change" };
  return (
    <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-1 sm:flex-nowrap">
      <div className="min-w-0 flex-1 basis-60">
        {children}
        {open && (
          <input
            type="text"
            autoFocus={asked}
            value={value}
            aria-label={`${words.label}: ${about}`}
            placeholder={words.hint}
            onChange={(event) => onChange(event.target.value)}
            className="rise mt-2"
          />
        )}
      </div>
      {/* One button for both, so the focus stays on it. */}
      <button type="button" aria-label={`${words.button}: ${about}`} onClick={press} className="-my-1 inline-flex min-h-9 shrink-0 max-sm:-ml-2.5 items-center gap-1.5 rounded-lg px-2.5 text-sm font-semibold text-primary hover:bg-soft pointer-coarse:min-h-11">
        <Icon name={open ? "sendBack" : "edit"} size={16} />
        {words.button}
      </button>
    </div>
  );
}

/** The same entries with one changed, or taken out. */
export function put(all: Record<string, string>, name: string, value: string | undefined): Record<string, string> {
  const { [name]: _old, ...rest } = all;
  return value === undefined ? rest : { ...rest, [name]: value };
}
