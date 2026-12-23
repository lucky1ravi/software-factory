import { useState } from "react";

import { useApps } from "../../api/queries";
import Button from "../../components/Button";

interface Props {
  needsApp: boolean;
  disabled: boolean;
  onSend: (app: string) => void;
}

export default function ResumeForm({ needsApp, disabled, onSend }: Props) {
  const apps = useApps();
  const [app, setApp] = useState("");
  return (
    <div className="flex flex-wrap items-end gap-3">
      {needsApp && (
        <label className="font-semibold">
          Which app is this about?
          <select value={app} onChange={(e) => setApp(e.target.value)} className="mt-1 font-normal">
            <option value="">Choose an app</option>
            {apps.data?.filter((a) => a.has_code).map((a) => <option key={a.name}>{a.name}</option>)}
          </select>
        </label>
      )}
      <Button disabled={disabled || (needsApp && !app)} onClick={() => onSend(app)}>Continue the run</Button>
    </div>
  );
}
