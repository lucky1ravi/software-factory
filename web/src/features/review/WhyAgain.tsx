import Markdown from "../../components/Markdown";

/** Why a gate waits again although somebody approved it, such as a merge that failed. */
export default function WhyAgain({ text }: { text: string }) {
  if (!text) return null;
  return <div className="rounded-lg border-l-4 border-l-attn bg-soft px-3 py-2"><Markdown text={text} /></div>;
}
