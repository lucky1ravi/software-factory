import type { ButtonHTMLAttributes } from "react";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  look?: "main" | "plain";
}

export const BUTTON = "inline-flex min-h-10 items-center justify-center gap-2 rounded-md px-4 py-1.5 font-semibold";

export const LOOKS = {
  main: "bg-primary text-primaryink hover:opacity-90",
  plain: "border border-rule bg-sheet hover:bg-soft",
};

export default function Button({ look = "main", type = "button", className = "", ...rest }: Props) {
  return <button type={type} className={`${BUTTON} disabled:opacity-50 ${LOOKS[look]} ${className}`} {...rest} />;
}
