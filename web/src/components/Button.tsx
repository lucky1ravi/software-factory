import type { ButtonHTMLAttributes } from "react";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  look?: "main" | "plain" | "yours";
}

const LOOKS = {
  main: "bg-ink text-ground",
  plain: "border-[1.5px] border-rule",
  yours: "bg-pink text-pinkink",
};

export default function Button({ look = "main", type = "button", className = "", ...rest }: Props) {
  return (
    <button
      type={type}
      className={`min-h-11 rounded-lg px-5 py-2 font-semibold disabled:opacity-50 ${LOOKS[look]} ${className}`}
      {...rest}
    />
  );
}
