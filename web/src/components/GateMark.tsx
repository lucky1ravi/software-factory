const LOOKS = {
  done: "border-primary bg-primary text-primaryink",
  waiting: "border-attn bg-attn text-attnink",
  later: "border-rule bg-sheet text-mute",
};

interface Props {
  state: string;
}

/** Where a person decides: ticked once approved, marked when it waits for you. */
export default function GateMark({ state }: Props) {
  const look = state === "done" ? "done" : state === "waiting" ? "waiting" : "later";
  return (
    <span aria-hidden="true" className={`grid size-5 shrink-0 place-items-center rounded border-2 text-xs font-bold leading-none ${LOOKS[look]}`}>
      {look === "done" ? "✓" : look === "waiting" ? "!" : ""}
    </span>
  );
}
