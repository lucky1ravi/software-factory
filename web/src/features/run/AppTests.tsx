/** What GitHub's tests of the app said. Bad news stands out. */
export default function AppTests({ result, text }: { result: string; text: string }) {
  if (result === "waiting" || result === "passed" || result === "none") {
    return <p className="text-mute">{text}</p>;
  }
  return <p className="rounded-lg border-l-4 border-l-attn bg-soft px-3 py-2 font-semibold">{text}</p>;
}
