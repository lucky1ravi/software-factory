export interface Figure {
  label: string;
  value: string | number;
  href?: string;
  attention?: boolean;
}

/** The few numbers that say how things stand. */
export default function Figures({ figures }: { figures: Figure[] }) {
  return (
    <ul className="grid gap-3 sm:grid-cols-3 xl:grid-cols-6">
      {figures.map((figure) => {
        const inside = (
          <>
            <span className="block text-sm text-mute">{figure.label}</span>
            <span className={`block font-head text-2xl font-semibold tabular-nums ${figure.attention ? "text-attn" : ""}`}>{figure.value}</span>
          </>
        );
        const look = "block h-full rounded-xl border border-rule bg-sheet px-4 py-3";
        return (
          <li key={figure.label}>
            {figure.href ? <a href={figure.href} className={`${look} hover:bg-soft`}>{inside}</a> : <div className={look}>{inside}</div>}
          </li>
        );
      })}
    </ul>
  );
}
