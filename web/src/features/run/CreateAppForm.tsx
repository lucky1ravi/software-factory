import { useState, type FormEvent } from "react";

import AppKind from "../../components/AppKind";
import AppVisibility from "../../components/AppVisibility";
import Button from "../../components/Button";

interface Props {
  disabled: boolean;
  /** What the request form asked for, so it isn't typed twice. */
  asked?: { name: string; kind: string; private?: boolean } | null;
  /** "private" if so, the kind and the name, as the factory's command reads them. */
  onCreate: (words: string) => void;
}

export default function CreateAppForm({ disabled, asked, onCreate }: Props) {
  const [name, setName] = useState(asked?.name ?? "");
  const [kind, setKind] = useState(asked?.kind ?? "");
  const [isPrivate, setPrivate] = useState(asked?.private ?? false);
  const submit = (event: FormEvent) => {
    event.preventDefault();
    onCreate(`${isPrivate ? "private " : ""}${kind} ${name.trim()}`);
  };
  return (
    <form onSubmit={submit} className="max-w-xl space-y-3">
      <p>This is a new product, so it needs an app of its own. The factory makes a repository for it, puts a safe start in it, and goes on by itself.</p>
      <label className="block font-semibold">
        Name of the app
        <input required minLength={3} maxLength={40} pattern="[A-Za-z][A-Za-z0-9 \-]*[A-Za-z0-9]" title="Letters, numbers, spaces or hyphens" value={name} onChange={(e) => setName(e.target.value)} placeholder="Loan Calculator" className="mt-1 font-normal" />
      </label>
      <AppKind value={kind} onChange={setKind} />
      <AppVisibility isPrivate={isPrivate} onChange={setPrivate} />
      <p className="text-mute">The next agent starts straight away and uses your Claude plan.</p>
      <Button type="submit" disabled={disabled || !kind || name.trim().length < 3}>Create the app</Button>
    </form>
  );
}
