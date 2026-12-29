import { useState, type FormEvent } from "react";

import { post } from "../../api/client";
import { useOwnership, useSend } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";
import Loading from "../../components/Loading";
import { productLink } from "../../router";

const logins = (text: string) => text.split(/[\s,]+/).filter(Boolean);
const sendTeam = ({ name, ...body }: { name: string; members?: string[]; remove?: boolean }) =>
  post(`/api/teams/${encodeURIComponent(name)}`, body);

function Team({ name, members, products, editable }: { name: string; members: string[]; products: string[]; editable: boolean }) {
  const [text, setText] = useState(members.join(", "));
  const [asked, setAsked] = useState(false);
  const send = useSend(sendTeam);
  return (
    <Card title={name}>
      {editable ? (
        <label className="block font-semibold">
          Members <span className="font-normal text-mute">GitHub user names, with commas between them.</span>
          <textarea rows={2} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
        </label>
      ) : (
        <p>{members.join(", ") || "No members yet."}</p>
      )}
      <p className="mt-2 text-sm text-mute">
        Looks after:{" "}
        {products.length
          ? products.map((product, index) => (
              <span key={product}>
                {index > 0 && ", "}
                <a href={productLink(product)} className="underline underline-offset-4">{product}</a>
              </span>
            ))
          : "nothing yet. Choose the team on a product's page."}
      </p>
      {editable && (
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <Button disabled={send.isPending} onClick={() => send.mutate({ name, members: logins(text) })}>Save {name}</Button>
          {asked ? (
            <>
              <strong>Remove {name}?</strong>
              <Button look="plain" onClick={() => send.mutate({ name, remove: true })}>Yes</Button>
              <Button look="plain" onClick={() => setAsked(false)}>No</Button>
            </>
          ) : (
            <Button look="plain" onClick={() => setAsked(true)}>Remove team</Button>
          )}
        </div>
      )}
      <ErrorNote error={send.error} />
    </Card>
  );
}

function NewTeam() {
  const [name, setName] = useState("");
  const [text, setText] = useState("");
  const send = useSend(sendTeam);
  const submit = (event: FormEvent) => {
    event.preventDefault();
    send.mutate(
      { name: name.trim(), members: logins(text) },
      { onSuccess: () => { setName(""); setText(""); } },
    );
  };
  return (
    <Card title="A new team">
      <form onSubmit={submit} className="space-y-3">
        <label className="block font-semibold">
          Name
          <input required maxLength={40} value={name} onChange={(e) => setName(e.target.value)} className="mt-1 font-normal" />
        </label>
        <label className="block font-semibold">
          Members <span className="font-normal text-mute">GitHub user names, with commas between them.</span>
          <textarea rows={2} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
        </label>
        <Button type="submit" disabled={send.isPending}>Add the team</Button>
        <ErrorNote error={send.error} />
      </form>
    </Card>
  );
}

export default function TeamsPage() {
  const found = useOwnership();
  if (!found.data) return <Loading error={found.error} />;
  const { teams, products, editable } = found.data;
  return (
    <>
      <Band title="Teams" note="A team looks after products. Its members see them under Mine." />
      <Body>
        {found.data.public && (
          <p role="note" className="rounded-xl border border-l-4 border-rule border-l-attn bg-sheet p-4 sm:px-5">
            <span className="font-semibold">Anyone can read these.</span> This factory's repository is public on GitHub, so team names and user names are too.
          </p>
        )}
        {teams.length === 0 && !editable && <Card><p className="text-mute">No team yet.</p></Card>}
        <div className="grid items-start gap-5 xl:grid-cols-2">
          {teams.map((team) => (
            <Team
              key={`${team.name} ${team.members.join()}`}
              {...team}
              editable={editable}
              products={Object.keys(products).filter((name) => products[name]!.team === team.name).sort()}
            />
          ))}
          {editable && <NewTeam />}
        </div>
      </Body>
    </>
  );
}
