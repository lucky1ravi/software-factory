import { useState } from "react";

import Button from "../../components/Button";

interface Props {
  label: string;
  button: string;
  required?: boolean;
  look?: "main" | "plain";
  disabled: boolean;
  onSend: (text: string) => void;
}

export default function TextForm({ label, button, required = false, look = "main", disabled, onSend }: Props) {
  const [text, setText] = useState("");
  return (
    <form
      className="space-y-3"
      onSubmit={(event) => {
        event.preventDefault();
        onSend(text);
      }}
    >
      <label className="block font-semibold">
        {label}
        <textarea rows={4} required={required} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
      </label>
      <Button type="submit" look={look} disabled={disabled || (required && !text.trim())}>{button}</Button>
    </form>
  );
}
