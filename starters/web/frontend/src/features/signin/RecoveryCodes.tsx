import { useState } from "react";
import { Button } from "../../components/Button";
import { Action } from "../../kit/parts";

/** Shown once, right after the phone was set up. */
export function RecoveryCodes({ codes, onDone }: { codes: string[]; onDone: () => void }) {
  const [told, setTold] = useState("");
  const all = codes.join("\r\n");
  const copy = () =>
    navigator.clipboard.writeText(all).then(
      () => setTold("Copied."),
      () => setTold("This browser doesn't let the page copy. Save them as a file, or write them down."),
    );
  return (
    <>
      <ul className="door-codes">
        {codes.map((code) => (
          <li key={code}>{code}</li>
        ))}
      </ul>
      <div className="k-acts">
        <Action small icon="copy" onClick={() => void copy()}>
          Copy
        </Action>
        <a
          className="k-btn small"
          href={`data:text/plain;charset=utf-8,${encodeURIComponent(all)}`}
          download="recovery-codes.txt"
        >
          Save as a file
        </a>
      </div>
      <p role="status" className="k-quiet">
        {told}
      </p>
      <Button type="button" onClick={onDone}>
        I have saved them
      </Button>
    </>
  );
}
