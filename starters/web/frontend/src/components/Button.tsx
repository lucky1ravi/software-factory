import type { ButtonHTMLAttributes } from "react";
import { Action } from "../kit/parts";

/** The one button of a form before the sign-in, as wide as its fields. */
export function Button(props: ButtonHTMLAttributes<HTMLButtonElement>) {
  return <Action {...props} look="main" style={{ width: "100%" }} />;
}
