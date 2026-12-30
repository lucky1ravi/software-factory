import type { ReactNode } from "react";

import Icon, { type IconName } from "./Icon";

const TONES: Record<string, { look: string; sign: string; icon: IconName }> = {
  /** A person has to know it before they decide. */
  attn: { look: "border-attn/30 bg-attnsoft", sign: "text-attn", icon: "warning" },
  warn: { look: "border-warn/30 bg-warnsoft", sign: "text-warn", icon: "warning" },
  info: { look: "border-rule bg-soft", sign: "text-primary", icon: "bulb" },
};

interface Props {
  tone?: "attn" | "warn" | "info";
  role?: "note" | "alert" | "status";
  children: ReactNode;
}

/** A few words that must not be missed. */
export default function Note({ tone = "attn", role = "note", children }: Props) {
  const { look, sign, icon } = TONES[tone]!;
  return (
    <div role={role} className={`rise flex gap-3 rounded-xl border px-4 py-3 ${look}`}>
      <Icon name={icon} className={`mt-px ${sign}`} />
      <div className="min-w-0 flex-1">{children}</div>
    </div>
  );
}
