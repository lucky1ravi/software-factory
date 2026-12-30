import Note from "../../components/Note";

/** What GitHub's tests of the app said. Bad news stands out. */
export default function AppTests({ result, text }: { result: string; text: string }) {
  if (result === "waiting" || result === "passed" || result === "none") {
    return <p className="text-mute">{text}</p>;
  }
  return <Note><p className="font-semibold">{text}</p></Note>;
}
