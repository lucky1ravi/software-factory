import { useState, type ReactNode } from "react";

import type { Detail } from "../../api/types";
import Button from "../../components/Button";
import Icon from "../../components/Icon";
import Sheet from "../../components/Sheet";
import Tag from "../../components/Tag";
import DocumentText from "./DocumentText";
import { sections } from "./documentGroups";

interface Props {
  detail: Detail;
  /** A document to open at once. */
  file?: string;
  onClose: () => void;
}

/** One group of what was found. A long one stays closed until somebody searches. */
function Group({ title, count, open, children }: { title: string; count: number; open: boolean; children: ReactNode }) {
  if (count === 0) return null;
  return (
    <details open={open} className="border-b border-rule last:border-b-0">
      <summary className="flex min-h-12 items-center font-semibold hover:text-primary">
        <h3 className="flex-1 text-[length:inherit]">{title}</h3>
        <span className="font-normal text-mute tabular-nums">{count}</span>
      </summary>
      <div className="pb-4">{children}</div>
    </details>
  );
}

/**
 * Everything that is known by now, to look something up without leaving the page: the
 * numbers, the small rules, the faults and the documents.
 */
export default function LookUp({ detail, file, onClose }: Props) {
  const { summary, review, seen } = detail;
  const [open, setOpen] = useState(file ?? "");
  const [wanted, setWanted] = useState("");
  const word = wanted.trim().toLowerCase();
  const has = (...texts: string[]) => texts.some((text) => text.toLowerCase().includes(word));
  const doc = detail.documents.find((one) => one.name === open);
  if (open) {
    return (
      <Sheet
        side="right"
        title={doc?.title ?? open}
        onClose={onClose}
        tools={!file && <Button look="plain" onClick={() => setOpen("")}><Icon name="back" size={18} /> Back to the search</Button>}
      >
        <div className="reading"><DocumentText id={summary.id} name={open} seen={seen} /></div>
      </Sheet>
    );
  }
  const targets = review.targets.filter((one) => has(one.topic, one.target, one.note));
  const faults = review.faults.filter((one) => has(...(one.plain?.length ? one.plain : one.texts)));
  const themes = review.themes.map((theme) => ({ ...theme, rules: theme.rules.filter((rule) => has(rule.plain || rule.text)) }));
  const documents = sections(detail.documents.filter((one) => one.group !== "Prototype" && has(one.title))).flatMap((section) => [
    ...section.documents.map((one) => ({ ...one, place: section.name })),
    ...section.tasks.flatMap((task) => task.documents.map((one) => ({ ...one, place: task.name }))),
  ]);
  const found = targets.length + faults.length + documents.length + themes.reduce((sum, theme) => sum + theme.rules.length, 0);
  return (
    <Sheet side="right" title="What is settled so far" about="From your request, your answers, and what the agents filled in." onClose={onClose}>
      <input type="search" aria-label="Find something" placeholder="Find something, such as password" value={wanted} onChange={(event) => setWanted(event.target.value)} />
      <p role="status" className="mt-1 mb-2 min-h-6 text-sm text-mute">{word && (found > 0 ? `${found} found` : "Nothing has these words")}</p>
      <Group title="Numbers to reach" count={targets.length} open>
        <dl className="divide-y divide-rule rounded-xl border border-rule">
          {targets.map((one, at) => (
            <div key={at} className="gap-4 px-4 py-2.5 sm:flex">
              <dt className="shrink-0 text-mute sm:w-44">{one.topic}</dt>
              <dd className="min-w-0 flex-1 font-semibold first-letter:uppercase">{one.target}</dd>
              {one.assumed && <dd><Tag>Nobody said this</Tag></dd>}
            </div>
          ))}
        </dl>
      </Group>
      {themes.map((theme) => (
        <Group key={theme.title} title={theme.title} count={theme.rules.length} open={word !== ""}>
          <ul className="list-disc space-y-1.5 pl-5 marker:text-mute">{theme.rules.map((rule) => <li key={rule.text}>{rule.plain || rule.text}</li>)}</ul>
        </Group>
      ))}
      <Group title="Known faults" count={faults.length} open={word !== ""}>
        <ul className="list-disc space-y-1.5 pl-5 marker:text-mute">
          {faults.map((one) => <li key={one.texts[0]}><b className="font-semibold">{one.title}</b> {one.more}</li>)}
        </ul>
      </Group>
      <Group title="Documents" count={documents.length} open={word !== ""}>
        <ul>
          {documents.map((one) => (
            <li key={one.name}>
              <button type="button" onClick={() => setOpen(one.name)} className="flex min-h-9 w-full items-center gap-3 rounded-lg px-2 text-left hover:bg-soft pointer-coarse:min-h-11">
                <Icon name="document" size={18} className="text-mute" />
                <span className="min-w-0 flex-1 font-medium">{one.title}</span>
                <span className="text-sm text-mute">{one.place}</span>
              </button>
            </li>
          ))}
        </ul>
      </Group>
    </Sheet>
  );
}
