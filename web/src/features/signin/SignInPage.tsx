import { useState } from "react";

import { post } from "../../api/client";
import { useSend } from "../../api/queries";
import Barrier from "../../components/Barrier";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import { useTitle } from "../../components/useTitle";

interface Props {
  problem: string;
  web: boolean;
}

/** The way in: one key, and how to get one. */
export default function SignInPage({ problem, web }: Props) {
  const [token, setToken] = useState("");
  const send = useSend((value: string) => post("/api/setup", { token: value }));
  const title = web ? "Sign in to your factory" : "Connect the app to your factory";
  useTitle(title);
  return (
    <main className="mx-auto flex min-h-dvh max-w-lg flex-col justify-center gap-6 px-4 py-10">
      <p className="flex items-center gap-3 font-head text-lg font-semibold">
        <Barrier size={30} /> Software factory
      </p>
      <div className="rise rounded-2xl border border-rule bg-sheet shadow-card">
        <form
          className="space-y-4 p-5 sm:p-7"
          onSubmit={(event) => {
            event.preventDefault();
            send.mutate(token, { onSuccess: () => setToken("") });
          }}
        >
          <div>
            <h1>{title}</h1>
            <p className="mt-1 text-mute">
              {web
                ? "Your GitHub key is your sign-in. This browser keeps it for 7 days, locked. Save it in your password manager."
                : "You do this once. The key stays on this computer, in its password store."}
            </p>
          </div>
          <label className="block font-semibold">
            Key
            <input type="password" required autoComplete="off" value={token} onChange={(e) => setToken(e.target.value)} className="mt-1 font-normal" />
          </label>
          {problem && !send.error && <ErrorNote error={new Error(problem)} />}
          <ErrorNote error={send.error} />
          <Button type="submit" className="w-full" disabled={send.isPending}>{web ? "Sign in" : "Connect"}</Button>
        </form>
        {/* Somebody who comes back has a key. The first time, everybody needs one. */}
        <details open={!web} className="border-t border-rule px-5 sm:px-7">
          <summary className="flex min-h-12 items-center font-semibold">No key yet? Make one on GitHub</summary>
          <ol className="list-decimal space-y-1.5 pb-6 pl-5 marker:text-mute">
            <li>
              Open{" "}
              <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noreferrer noopener" className="link">
                GitHub's page for a fine-grained token
              </a>
              .
            </li>
            <li>Under "Repository access", pick only the software-factory repository.</li>
            <li>Under "Permissions", set Contents to read, Issues to read and write, and Actions to read and write.</li>
            <li>Create it, copy it, and paste it here. Don't paste it anywhere else.</li>
          </ol>
        </details>
      </div>
    </main>
  );
}
