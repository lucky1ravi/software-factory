import Markdown from "../../components/Markdown";
import Note from "../../components/Note";

/** Why a gate waits again although somebody approved it, such as a merge that failed. */
export default function WhyAgain({ text }: { text: string }) {
  return text ? <Note><Markdown text={text} /></Note> : null;
}
