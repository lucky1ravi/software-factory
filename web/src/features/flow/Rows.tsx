import Icon from "../../components/Icon";

export interface Row {
  /** What was asked. */
  title: string;
  /** What counts as the answer now. */
  words: string;
  /** Where it can be changed, and what the link to it says. */
  href: string;
  link: string;
}

interface Props {
  title: string;
  about?: string;
  rows: Row[];
}

/** What a person chose, with the way back to each of it. */
export default function Rows({ title, about, rows }: Props) {
  if (rows.length === 0) return null;
  return (
    <section aria-label={title}>
      <h2 className="text-base">{title} <span className="font-normal text-mute tabular-nums">{rows.length}</span></h2>
      {about && <p className="text-mute">{about}</p>}
      <ul className="mt-2 divide-y divide-rule rounded-xl border border-rule">
        {rows.map((row, at) => (
          <li key={at} className="flex items-start justify-between gap-4 py-2.5 pr-2.5 pl-4">
            <span className="min-w-0">
              <span className="block text-sm text-mute">{row.title}</span>
              <span className="block font-semibold first-letter:uppercase">{row.words}</span>
            </span>
            <a href={row.href} aria-label={`${row.link}: ${row.title}, ${row.words}`} className="flex min-h-9 shrink-0 items-center gap-1.5 rounded-lg px-2.5 text-sm font-semibold text-primary hover:bg-soft pointer-coarse:min-h-11">
              <Icon name="edit" size={16} />
              {row.link}
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}
