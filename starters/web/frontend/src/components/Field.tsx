import { useId, useState, type InputHTMLAttributes } from "react";

interface Props extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  hint?: string;
}

/** A field of the pages before the sign-in. Other forms use FormPanel. */
export function Field({ label, hint, ...input }: Props) {
  const id = useId();
  const [shown, setShown] = useState(false);
  const secret = input.type === "password";
  return (
    <div className="k-field">
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <label htmlFor={id}>{label}</label>
        {secret && (
          <button type="button" className="k-link" aria-pressed={shown} onClick={() => setShown(!shown)}>
            {shown ? "Hide" : "Show"}
            <span className="k-hide"> what you type</span>
          </button>
        )}
      </div>
      <input
        id={id}
        className="k-in-text"
        aria-describedby={hint ? `${id}-hint` : undefined}
        {...input}
        type={secret && shown ? "text" : input.type}
      />
      {hint && <small id={`${id}-hint`}>{hint}</small>}
    </div>
  );
}
