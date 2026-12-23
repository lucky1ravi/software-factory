import { useState } from "react";

import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import Button from "../../components/Button";
import Card from "../../components/Card";
import ErrorNote from "../../components/ErrorNote";

interface Props {
  problem: string;
  web: boolean;
}

export default function SignInPage({ problem, web }: Props) {
  const [token, setToken] = useState("");
  const send = useSend((value: string) => post("/api/setup", { token: value }));
  return (
    <>
      <Band
        title={web ? "Sign in to your factory" : "Connect the app to your factory"}
        note={
          web
            ? "Your GitHub key is your sign-in. This browser keeps it for 7 days, locked. Save it in your password manager."
            : "You do this once. The key stays on this computer, in its password store."
        }
      />
      <Body>
        <Card title={web ? "No key yet? Make one on GitHub" : "Make a key on GitHub"}>
          <ol className="max-w-2xl list-decimal space-y-1 pl-5">
            <li>
              Open{" "}
              <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noreferrer noopener" className="font-semibold underline">
                GitHub's page for a fine-grained token
              </a>
              .
            </li>
            <li>Under "Repository access", pick only the software-factory repository.</li>
            <li>Under "Permissions", set Contents to read, Issues to read and write, and Actions to read and write.</li>
            <li>Create it, copy it, and paste it below. Don't paste it anywhere else.</li>
          </ol>
          <form
            className="mt-5 max-w-2xl space-y-3"
            onSubmit={(event) => {
              event.preventDefault();
              send.mutate(token, { onSuccess: () => setToken("") });
            }}
          >
            <label className="block font-semibold">
              Key
              <input type="password" required autoComplete="off" value={token} onChange={(e) => setToken(e.target.value)} className="mt-1 font-normal" />
            </label>
            {problem && !send.error && <ErrorNote error={new Error(problem)} />}
            <ErrorNote error={send.error} />
            <Button type="submit" disabled={send.isPending}>{web ? "Sign in" : "Connect"}</Button>
          </form>
        </Card>
      </Body>
    </>
  );
}
