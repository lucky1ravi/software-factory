import Icon from "./Icon";

const LOOKS = {
  done: "border-primary bg-primary text-primaryink",
  waiting: "border-attn bg-attn text-attnink",
  later: "border-edge/60 bg-sheet",
};

interface Props {
  state: string;
}

/** Where a person decides: ticked once approved, marked when it waits for you. */
export default function GateMark({ state }: Props) {
  const look = state === "done" ? "done" : state === "waiting" ? "waiting" : "later";
  return (
    <span aria-hidden="true" className={`grid size-[1.125rem] shrink-0 place-items-center rounded-[5px] border-[1.5px] text-xs leading-none font-bold ${LOOKS[look]}`}>
      {look === "done" && <Icon name="check" size={12} />}
      {look === "waiting" && "!"}
    </span>
  );
}
