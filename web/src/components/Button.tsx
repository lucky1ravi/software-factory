import type { ButtonHTMLAttributes } from "react";

import Icon, { type IconName } from "./Icon";
import Tip from "./Tip";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  look?: keyof typeof LOOKS;
}

export const BUTTON =
  "inline-flex min-h-9 items-center justify-center gap-2 rounded-lg px-3.5 py-1.5 text-left font-semibold transition-[background-color,border-color,color,box-shadow,translate] duration-150 active:translate-y-px pointer-coarse:min-h-11";

export const LOOKS = {
  main: "bg-primary text-primaryink shadow-card hover:bg-primarydeep",
  plain: "border border-edge/45 bg-sheet shadow-card hover:border-edge hover:bg-soft",
  /** For what is there if somebody looks for it. */
  quiet: "text-mute hover:bg-soft hover:text-ink",
};

export default function Button({ look = "main", type = "button", className = "", ...rest }: Props) {
  return <button type={type} className={`${BUTTON} disabled:pointer-events-none disabled:opacity-50 ${LOOKS[look]} ${className}`} {...rest} />;
}

interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  icon: IconName;
  /** What it does. A person sees it when the pointer rests on the button. */
  label: string;
  /** These words come beside the button, and not under it. */
  beside?: boolean;
}

/** A button that shows only a picture. */
export function IconButton({ icon, label, beside, className = "", ...rest }: IconButtonProps) {
  return (
    <Tip words={label} beside={beside}>
      <button
        type="button"
        aria-label={label}
        className={`grid size-9 shrink-0 place-items-center rounded-lg text-mute transition-colors hover:bg-soft hover:text-ink pointer-coarse:size-11 ${className}`}
        {...rest}
      >
        <Icon name={icon} />
      </button>
    </Tip>
  );
}
