import { useState } from "react";

import { post } from "../../api/client";
import { useOwnership, useSend } from "../../api/queries";
import type { Ownership } from "../../api/types";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";

function Form({ product, data }: { product: string; data: Ownership }) {
  const saved = data.products[product] ?? { owner: "", team: "" };
  const [owner, setOwner] = useState(saved.owner);
  const [team, setTeam] = useState(saved.team);
  const send = useSend(() => post(`/api/owners/${encodeURIComponent(product)}`, { owner, team }));
  return (
    <div className="space-y-3">
      <label className="block font-semibold">
        Owner <span className="font-normal text-mute">A GitHub user name{data.public ? ". Anyone can read it." : "."}</span>
        <input maxLength={40} value={owner} onChange={(e) => setOwner(e.target.value)} className="mt-1 font-normal" />
      </label>
      <label className="block font-semibold">
        Team
        <select value={team} onChange={(e) => setTeam(e.target.value)} className="mt-1 font-normal">
          <option value="">No team</option>
          {data.teams.map((one) => <option key={one.name}>{one.name}</option>)}
        </select>
      </label>
      <Button disabled={send.isPending || (owner === saved.owner && team === saved.team)} onClick={() => send.mutate(undefined)}>
        Save
      </Button>
      <ErrorNote error={send.error} />
    </div>
  );
}

/** Who looks after one product. */
export default function OwnerCard({ product }: { product: string }) {
  const found = useOwnership();
  const saved = found.data?.products[product];
  return (
    <Card title="Who looks after it">
      {!found.data ? (
        <p className="text-mute">{found.error ? found.error.message : "Reading…"}</p>
      ) : found.data.editable ? (
        <Form key={`${saved?.owner} ${saved?.team}`} product={product} data={found.data} />
      ) : (
        <p>
          Owner: {saved?.owner || "nobody yet"}. Team: {saved?.team || "none"}.
        </p>
      )}
    </Card>
  );
}
