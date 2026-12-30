import type { ReactNode } from "react";

import Icon, { type IconName } from "./Icon";

const TONES = {
  /** It needs you. */
  attn: "bg-attn text-attnink",
  attnsoft: "bg-attnsoft text-attn",
  ok: "bg-oksoft text-ok",
  warn: "bg-warnsoft text-warn",
  info: "bg-chosen text-primary",
  quiet: "bg-soft text-mute",
};

export type Tone = keyof typeof TONES;

interface Props {
  tone?: Tone;
  icon?: IconName;
  children: ReactNode;
}

/** One or two words about something, such as its state. */
export default function Tag({ tone = "quiet", icon, children }: Props) {
  return (
    <span className={`inline-flex shrink-0 items-center gap-1 rounded-full px-2 py-0.5 text-[0.8125rem] leading-snug font-semibold whitespace-nowrap ${TONES[tone]}`}>
      {icon && <Icon name={icon} size={14} />}
      {children}
    </span>
  );
}
