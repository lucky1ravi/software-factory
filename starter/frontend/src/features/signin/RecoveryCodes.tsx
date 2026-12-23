import { Button } from "../../components/Button";

/** Shown once, right after the phone was set up. */
export function RecoveryCodes({ codes, onDone }: { codes: string[]; onDone: () => void }) {
  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold">Save your recovery codes</h2>
      <p>
        If you lose your phone, one of these codes lets you in. Keep them somewhere safe, apart
        from your password. They are not shown again.
      </p>
      <ul className="space-y-1 rounded border border-line p-3 font-mono text-sm">
        {codes.map((code) => (
          <li key={code}>{code}</li>
        ))}
      </ul>
      <Button type="button" onClick={onDone}>
        I have saved them
      </Button>
    </div>
  );
}
