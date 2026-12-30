import { useState, type ReactNode } from "react";

import { useDecide } from "../../api/queries";
import type { Decision, Detail } from "../../api/types";
import Button from "../../components/Button";
import ErrorNote from "../../components/ErrorNote";
import Menu, { type MenuItem } from "../../components/Menu";
import Sheet from "../../components/Sheet";
import FeedbackForm from "./FeedbackForm";

/** What can be done with a request now and then. */
export type More = "change" | "limit" | "teach" | "stop";

const TITLES: Record<More, string> = {
  change: "Change the request",
  limit: "Set the money limit",
  teach: "Teach an agent",
  stop: "Stop this run",
};

const ICONS = { change: "edit", limit: "coin", teach: "bulb", stop: "stop" } as const;

/** All of it in one menu, out of the way. */
export function MoreMenu({ detail, onPick }: { detail: Detail; onPick: (what: More) => void }) {
  const { actions, feedback, agents } = detail;
  const can: Record<More, boolean> = { change: actions.change, limit: actions.limit, teach: feedback && agents.length > 0, stop: actions.stop };
  const items = (Object.keys(TITLES) as More[])
    .filter((what) => can[what])
    .map((what): MenuItem => ({ icon: ICONS[what], label: TITLES[what], onPick: () => onPick(what) }));
  return <Menu label="More for this request" items={items} />;
}

interface Props {
  what: More;
  detail: Detail;
  onClose: () => void;
}

/** One of them, in a window over the page. */
export default function MoreActions({ what, detail, onClose }: Props) {
  const { summary, seen, agents } = detail;
  const decide = useDecide(summary);
  const [text, setText] = useState("");
  const send = (command: Decision["command"]) => decide.mutate({ command, seen, ...(text && { text }) });
  const form = (command: Decision["command"], button: string, field: ReactNode) => (
    <form
      className="space-y-4"
      onSubmit={(event) => {
        event.preventDefault();
        send(command);
      }}
    >
      {field}
      <ErrorNote error={decide.error} />
      <div className="flex gap-2.5">
        <Button type="submit" disabled={decide.isPending}>{button}</Button>
        <Button look="plain" onClick={onClose}>Cancel</Button>
      </div>
    </form>
  );
  const parts: Record<More, () => ReactNode> = {
    change: () =>
      form("change", "Change the request", (
        <label className="block font-semibold">
          What do you want different now?
          <textarea rows={5} required maxLength={20000} value={text} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
          <span className="mt-1 block font-normal text-mute">The requirements change first. Everything after them is done again, and every gate asks again.</span>
        </label>
      )),
    limit: () =>
      form("limit", "Set the limit", (
        <label className="block font-semibold">
          New limit in US$
          <input type="number" min={1} step={1} required value={text} placeholder={String(summary.limit_usd)} onChange={(e) => setText(e.target.value)} className="mt-1 font-normal" />
          <span className="mt-1 block font-normal text-mute">This request may use as much money as this. Then it stops and asks.</span>
        </label>
      )),
    stop: () => form("stop", "Yes, stop it", <p>Nothing more is built, and what is already merged stays. You can continue it later.</p>),
    teach: () => <FeedbackForm id={summary.id} agents={agents} />,
  };
  return (
    <Sheet title={TITLES[what]} onClose={onClose}>
      {decide.isSuccess ? (
        <div className="space-y-4">
          <p role="status">Sent. The factory picks it up in about a minute.</p>
          <Button onClick={onClose}>Close</Button>
        </div>
      ) : (
        parts[what]()
      )}
    </Sheet>
  );
}
