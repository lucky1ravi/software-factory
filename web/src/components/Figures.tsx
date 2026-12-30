export interface Figure {
  label: string;
  value: string | number;
  href?: string;
  attention?: boolean;
}

/** The few numbers that say how things stand, side by side in one strip. */
export default function Figures({ figures }: { figures: Figure[] }) {
  return (
    <ul className="grid grid-cols-2 gap-px overflow-hidden rounded-xl border border-rule bg-rule shadow-card @lg/main:grid-cols-3 @5xl/main:grid-cols-6">
      {figures.map((figure) => {
        const inside = (
          <>
            <span className="block text-sm text-mute">{figure.label}</span>
            <span className={`block font-head text-xl font-semibold tabular-nums ${figure.attention ? "text-attn" : ""}`}>{figure.value}</span>
          </>
        );
        const look = "block h-full bg-sheet px-4 py-3";
        return (
          <li key={figure.label}>
            {figure.href ? <a href={figure.href} className={`${look} transition-colors -outline-offset-2 hover:bg-soft`}>{inside}</a> : <div className={look}>{inside}</div>}
          </li>
        );
      })}
    </ul>
  );
}
