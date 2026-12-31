/** A round shape as a part of a line, so that every icon is one line. */
const ring = (x: number, y: number, r: number) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0 ${r} ${r} 0 1 0 ${-2 * r} 0`;

/** A box with round corners. */
const box = (x: number, y: number, w: number, h: number, r: number) =>
  `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 1 ${-r} ${r}h${2 * r - w}a${r} ${r} 0 0 1 ${-r} ${-r}v${2 * r - h}a${r} ${r} 0 0 1 ${r} ${-r}z`;

/** Drawn for this app on a field of 24 by 24, all with the same line. */
const SHAPES = {
  home: "M4 11.2 12 4.5l8 6.7v7.3a1.5 1.5 0 0 1-1.5 1.5H15v-5.5H9V20H5.5A1.5 1.5 0 0 1 4 18.5z",
  requests: "M9 6.5h11M9 12h11M9 17.5h11M4.7 6.5h.01M4.7 12h.01M4.7 17.5h.01",
  product: "M12 3.5l7.8 4.3v8.4L12 20.5l-7.8-4.3V7.8zM4.5 8 12 12.2 19.5 8M12 12.2v8",
  people: `${ring(9, 8.2, 3.2)}M3.2 19.5c.3-3.3 2.6-5.3 5.8-5.3s5.5 2 5.8 5.3M15.6 5.3a3.2 3.2 0 0 1 0 5.8M17.5 14.7c2 .7 3.1 2.4 3.3 4.8`,
  bulb: "M9.7 17.2c0-1.5-.6-2.3-1.5-3.2a5.7 5.7 0 1 1 7.6 0c-.9.9-1.5 1.7-1.5 3.2zM10 20.3h4",
  coin: `${ring(12, 12, 8.3)}M12 7v10M14.7 9.5c-.5-.8-1.5-1.2-2.7-1.2-1.5 0-2.7.7-2.7 1.9 0 2.5 5.5 1.2 5.5 3.8 0 1.2-1.2 1.9-2.8 1.9-1.3 0-2.4-.5-2.9-1.4`,
  report: `${box(5, 3.8, 14, 16.5, 1.8)}M9 15.8v-3M12 15.8V8.5M15 15.8v-5`,
  bell: "M6.3 10.2a5.7 5.7 0 0 1 11.4 0c0 4 1.8 5.8 1.8 5.8h-15s1.8-1.8 1.8-5.8M10 19.3a2.2 2.2 0 0 0 4 0",
  robot: `${box(5, 8.5, 14, 10.5, 2.5)}M12 8.5V5M12 4.6h.01M9.5 13v1.2M14.5 13v1.2M2.5 12.5v2.5M21.5 12.5v2.5`,
  chip: `${box(7, 7, 10, 10, 1.5)}M10 3.5V7M14 3.5V7M10 17v3.5M14 17v3.5M3.5 10H7M3.5 14H7M17 10h3.5M17 14h3.5`,
  layers: "M12 4l8 4-8 4-8-4zM4 12l8 4 8-4M4 16l8 4 8-4",
  plus: "M12 5v14M5 12h14",
  // Something at the side, and which way it goes with the next click.
  fold: `${box(3.5, 4.5, 17, 15, 2.2)}M9.2 4.5v15M16.2 9.4 13.6 12l2.6 2.6`,
  unfold: `${box(3.5, 4.5, 17, 15, 2.2)}M9.2 4.5v15M13.6 9.4l2.6 2.6-2.6 2.6`,
  foldRight: `${box(3.5, 4.5, 17, 15, 2.2)}M14.8 4.5v15M7.8 9.4l2.6 2.6-2.6 2.6`,
  close: "M6.5 6.5l11 11M17.5 6.5l-11 11",
  check: "M5 12.7l4.3 4.3L19 7.3",
  right: "M9.5 6l6 6-6 6",
  left: "M14.5 6l-6 6 6 6",
  down: "M6 9.5l6 6 6-6",
  forward: "M5 12h13.5M13 6.5l5.5 5.5-5.5 5.5",
  back: "M19 12H5.5M11 6.5 5.5 12l5.5 5.5",
  question: "M6.5 4.5h11A2.5 2.5 0 0 1 20 7v7a2.5 2.5 0 0 1-2.5 2.5h-6L7 20v-3.5h-.5A2.5 2.5 0 0 1 4 14V7a2.5 2.5 0 0 1 2.5-2.5zM10.2 9a1.9 1.9 0 1 1 2.7 1.7c-.6.3-.9.7-.9 1.2M12 13.9h.01",
  decide: "M12 21v-7M12 14c0-3.5-6-3-6-8M12 14c0-3.5 6-3 6-8M3.5 8 6 5.5 8.5 8M15.5 8 18 5.5 20.5 8",
  document: "M7 3.5h6.5L18.5 8.5v10.5A1.5 1.5 0 0 1 17 20.5H7A1.5 1.5 0 0 1 5.5 19V5A1.5 1.5 0 0 1 7 3.5zM13.5 3.5v5h5M9 13h6M9 16.5h6",
  activity: "M3.5 12.5h4l2.5-7 4 13 2.5-6h4",
  overview: `${box(4.2, 4.2, 6.3, 6.3, 1.2)}${box(13.5, 4.2, 6.3, 6.3, 1.2)}${box(4.2, 13.5, 6.3, 6.3, 1.2)}${box(13.5, 13.5, 6.3, 6.3, 1.2)}`,
  more: `${ring(5.5, 12, 0.6)}${ring(12, 12, 0.6)}${ring(18.5, 12, 0.6)}`,
  outside: "M14 4.5h5.5V10M19.5 4.5 11.5 12.5M10 5.5H6.5A1.5 1.5 0 0 0 5 7v10.5A1.5 1.5 0 0 0 6.5 19H17a1.5 1.5 0 0 0 1.5-1.5V14",
  download: "M12 4.5v10.5M7.5 10.5 12 15l4.5-4.5M5 19.5h14",
  print: `M7.5 9V4h9v5M7.5 17h-2A1.5 1.5 0 0 1 4 15.5v-5A1.5 1.5 0 0 1 5.5 9h13a1.5 1.5 0 0 1 1.5 1.5v5a1.5 1.5 0 0 1-1.5 1.5h-2M7.5 14h9v6h-9z`,
  copy: `${box(8.5, 8.5, 11, 11, 1.8)}M15.5 8.5V6A1.5 1.5 0 0 0 14 4.5H6A1.5 1.5 0 0 0 4.5 6v8A1.5 1.5 0 0 0 6 15.5h2.5`,
  search: `${ring(10.8, 10.8, 6.3)}M15.5 15.5l4.5 4.5`,
  edit: "M4.8 19.2l.8-3.9L15.7 5.2a1.7 1.7 0 0 1 2.4 0l.7.7a1.7 1.7 0 0 1 0 2.4L8.7 18.4zM13.8 7.1l3.1 3.1",
  sendBack: "M8.5 5 4 9.5 8.5 14M4 9.5h10.5a5 5 0 0 1 0 10H10",
  send: "M20.3 3.7 3.5 10.3l6.7 3.5 3.5 6.7zM20.3 3.7 10.2 13.8",
  clock: `${ring(12, 12, 8.3)}M12 7.3V12l3.2 2`,
  phone: `${box(7, 3, 10, 18, 2.2)}M11 18h2`,
  screen: `${box(3.5, 4.8, 17, 11.5, 1.8)}M9 20h6M12 16.3V20`,
  warning: "M12 4.2 20.8 19.3H3.2zM12 10v4.2M12 16.7h.01",
  shield: "M12 3.5l7 2.5v5.5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z",
  suggested: "M12 4l1.9 5.1L19 11l-5.1 1.9L12 18l-1.9-5.1L5 11l5.1-1.9zM18.5 16.5v4M16.5 18.5h4",
  gauge: "M5.5 18a8.3 8.3 0 1 1 13 0M12 13.3l3.7-4.3M12 13.3h.01",
  rules: "M10.5 6.5H20M10.5 12H20M10.5 17.5H20M4 6.7l1.3 1.3L7.7 5.5M4 12.2l1.3 1.3 2.4-2.5M4 17.7 5.3 19l2.4-2.5",
  larger: "M14.5 4.5h5v5M9.5 19.5h-5v-5M19.5 4.5l-6 6M4.5 19.5l6-6",
  code: `${ring(6.5, 6.5, 2.2)}${ring(6.5, 17.5, 2.2)}${ring(17.5, 17.5, 2.2)}M6.5 8.7v6.6M17.5 15.3v-5.3a2 2 0 0 0-2-2H12M14.3 5.7 12 8l2.3 2.3`,
  growth: "M4 17l5.5-5.5 3.5 3.5L20 8M15 8h5v5",
  power: "M12 4v7.5M7.5 7a7 7 0 1 0 9 0",
  archive: "M4.5 8.5h15V18a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 18zM3.5 4.5h17v4h-17zM10 12.5h4",
  law: "M12 4.5v15M7.5 19.5h9M5 7h14M5 7l-2.5 6.5h5zM19 7l-2.5 6.5h5zM2.5 13.5a2.5 2.5 0 0 0 5 0M16.5 13.5a2.5 2.5 0 0 0 5 0",
  stop: `${ring(12, 12, 8.3)}M9.3 9.3h5.4v5.4H9.3z`,
  again: "M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4v4.5H15",
  leave: "M13.5 4.5h4A1.5 1.5 0 0 1 19 6v12a1.5 1.5 0 0 1-1.5 1.5h-4M10 8l-4 4 4 4M6 12h8.5",
} satisfies Record<string, string>;

export type IconName = keyof typeof SHAPES;

interface Props {
  name: IconName;
  size?: number;
  className?: string;
}

/** A picture beside a word, or in a button that says its name in another way. */
export default function Icon({ name, size = 20, className = "" }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={`shrink-0 ${className}`}
    >
      <path d={SHAPES[name]} />
    </svg>
  );
}
