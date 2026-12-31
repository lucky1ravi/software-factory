import type { ReactNode } from "react";
import { flushSync } from "react-dom";

import Tag from "../../components/Tag";

export interface Offered {
  name: string;
  means?: string;
  suggested?: boolean;
  chosen: boolean;
}

interface Props {
  /** What is asked, for people who can't see that the title stands over it. */
  legend: string;
  options: Offered[];
  /** Several can be true at once. */
  many?: boolean;
  /** The place of the choice. The one after the last means their own words. */
  onChoose: (at: number) => void;
  own: {
    chosen: boolean;
    value: string;
    /** What this choice is called, where "Something else" doesn't say it. */
    name?: string;
    means?: string;
    /** What the field asks for. */
    label: string;
    hint?: string;
    /** A text to begin with, instead of an empty field. */
    start?: string;
    onChange: (text: string) => void;
  };
}

const FIELD = "own-words";

/** Chooses their own words, puts the keyboard into the field for them, and shows all of it. */
export function write(choose: () => void): void {
  flushSync(choose);
  const field = document.getElementById(FIELD);
  field?.focus();
  field?.scrollIntoView?.({ block: "nearest" });
}

interface ChoiceProps extends Offered {
  group: string;
  many: boolean;
  /** The key that chooses it. */
  number: number;
  onChoose: () => void;
  /** A click on the words does this instead. */
  onPress?: () => void;
  children?: ReactNode;
}

/** One answer that a person can give. The whole card can be pressed. */
function Choice({ group, many, number, name, means, suggested, chosen, onChoose, onPress, children }: ChoiceProps) {
  return (
    <div
      className={`rounded-xl border bg-sheet transition-[border-color,background-color,box-shadow] duration-150 has-[>label>input:focus-visible]:outline-2 has-[>label>input:focus-visible]:outline-offset-2 has-[>label>input:focus-visible]:outline-primary ${chosen ? "border-primary bg-chosen shadow-[inset_0_0_0_1px_var(--primary)]" : "border-edge/45 shadow-card hover:border-edge hover:shadow-lift"}`}
    >
      <label
        className="flex min-h-14 cursor-pointer items-center gap-3.5 px-4 py-2.5"
        onClick={(event) => {
          // The arrow keys act on the button itself, and pass over a choice that opens a field.
          if (!onPress || event.target instanceof HTMLInputElement) return;
          event.preventDefault();
          onPress();
        }}
      >
        <input type={many ? "checkbox" : "radio"} name={group} checked={chosen} onChange={onChoose} className="focus-visible:outline-none" />
        <span className="min-w-0 flex-1">
          <span className="block text-base leading-snug font-semibold">
            {name}
            {/* Beside the words, because the end of the line can be far away. */}
            {suggested && <span className="ml-2.5 inline-block align-middle"><Tag tone="info">Suggested</Tag></span>}
          </span>
          {means && <span className="block text-mute">{means}</span>}
        </span>
        <kbd aria-hidden="true" className="hidden lg:pointer-fine:inline-grid">{number}</kbd>
      </label>
      {children && <div className="rise space-y-2 px-4 pt-0.5 pb-4 sm:pl-12">{children}</div>}
    </div>
  );
}

/** Everything that can be answered, and always a field for their own words. */
export default function Choices({ legend, options, many = false, onChoose, own }: Props) {
  const last = options.length;
  const usual = { group: "choices", many };
  return (
    <fieldset className="one-by-one space-y-2.5">
      <legend className="sr-only">{legend}</legend>
      {options.map((option, at) => <Choice key={option.name} {...usual} {...option} number={at + 1} onChoose={() => onChoose(at)} />)}
      <Choice
        {...usual}
        name={own.name ?? "Something else"}
        means={own.chosen ? undefined : (own.means ?? "Say it in your own words")}
        number={last + 1}
        chosen={own.chosen}
        onChoose={() => onChoose(last)}
        onPress={() => (own.chosen && many ? onChoose(last) : write(() => own.chosen || onChoose(last)))}
      >
        {own.chosen && (
          <>
            <textarea id={FIELD} rows={3} aria-label={own.label} placeholder={own.hint} value={own.value} onChange={(event) => own.onChange(event.target.value)} />
            {own.start && !own.value && (
              <button type="button" className="link" onClick={() => write(() => own.onChange(own.start!))}>Start from the suggestion</button>
            )}
          </>
        )}
      </Choice>
    </fieldset>
  );
}
