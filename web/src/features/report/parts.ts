/** One thing that the auditor says needs somebody. */
export interface Point {
  kind: string;
  run: string;
  what: string;
  next: string;
}

export interface Parts {
  /** What the report says before its first heading. */
  lead: string;
  points: Point[];
  /** The other parts, under their headings, as written. */
  rest: { title: string; text: string }[];
}

const POINT = /^- \*\*(.+?)\*\*(?:, `([^`]+)`)?: ([\s\S]*?)(?: Next: ([\s\S]*))?$/;

/** Takes a report apart, so that what needs somebody can be seen at a glance. */
export function partsOf(body: string): Parts {
  const [lead = "", ...sections] = body.replace(/\r/g, "").split(/^### /m);
  const points: Point[] = [];
  const rest: Parts["rest"] = [];
  const after: string[] = [];
  for (const section of sections) {
    const [title = "", ...lines] = section.split("\n");
    const text = lines.join("\n").trim();
    // The points come first. What the factory adds below them is not part of the last one.
    const [list = "", ...below] = text.split(/\n\n(?!- )/);
    const found = title.trim() === "What needs somebody" ? list.split(/\n+(?=- )/).map((line) => POINT.exec(line.trim())) : [];
    // A report that is written another way is shown as it is.
    if (found.length && found.every(Boolean)) {
      for (const [, kind = "", run = "", what = "", next = ""] of found as RegExpExecArray[]) points.push({ kind, run, what, next });
      after.push(...below);
    } else {
      rest.push({ title: title.trim(), text });
    }
  }
  return { lead: [lead.trim(), ...after].filter(Boolean).join("\n\n"), points, rest };
}
