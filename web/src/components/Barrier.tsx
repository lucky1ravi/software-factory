interface Props {
  open?: boolean;
  size?: number;
}

/** The factory's mark: a gate that only a person opens. */
export default function Barrier({ open = false, size = 32 }: Props) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true" className="shrink-0 overflow-visible">
      <rect x="6" y="12" width="6" height="18" rx="2" className="fill-current" />
      <g className={open ? "barrier-up" : undefined} style={{ transformOrigin: "10px 16px", transform: open ? "rotate(-64deg)" : undefined }}>
        <rect x="7" y="13" width="25" height="7" rx="3.5" className={open ? "fill-primary" : "fill-attn"} />
        <path d="M15 13h4l-3 7h-4zM24 13h4l-3 7h-4z" fill="#fff" opacity={open ? 0.4 : 1} />
      </g>
    </svg>
  );
}
