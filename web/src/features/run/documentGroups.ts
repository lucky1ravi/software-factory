import type { RunDocument } from "../../api/types";

/** The stages of the work, in the order of the progress bar. */
export const STAGES = ["Scope", "Design", "Build", "Release", "Docs"];

export interface Section {
  name: string;
  documents: RunDocument[];
  /** The files of one task each, kept folded inside their stage. */
  tasks: { name: string; documents: RunDocument[] }[];
}

const OF_TASK = /^((?:.+: )?)(T-\d+): (.+)$/;

/** The stages, with the documents for a client after the design. What is no stage's own comes last. */
const AFTER = ["Scope", "Design", "Design documents", "Build", "Release", "Docs", "How it looks", "What you told the agents", "Rules that this run uses"];

/** The stages first, then pictures, what a person said and the rules. */
export function sections(documents: RunDocument[]): Section[] {
  const names = [...new Set(documents.map((doc) => doc.group))];
  const place = (name: string) => AFTER.indexOf(name);
  return names
    .sort((a, b) => place(a) - place(b))
    .map((name) => {
      const section: Section = { name, documents: [], tasks: [] };
      for (const doc of documents.filter((one) => one.group === name)) {
        const [, app, task, title] = (STAGES.includes(name) && OF_TASK.exec(doc.title)) || [];
        if (!task || !title) {
          section.documents.push(doc);
          continue;
        }
        const label = `${app}Task ${task}`;
        let found = section.tasks.find((one) => one.name === label);
        if (!found) section.tasks.push((found = { name: label, documents: [] }));
        found.documents.push({ ...doc, title });
      }
      return section;
    });
}
