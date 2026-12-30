import { Fragment } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { wrapping } from "./wrapping";

interface Props {
  text: string;
  /** Turns a link into an address in this app, or leaves it alone. */
  inApp?: (href: string) => string | null;
}

/** A long list that the factory folds away in its messages: its name, and what is inside. */
const FOLD = /<details><summary>(.*?)<\/summary>([\s\S]*?)<\/details>/;

/**
 * Shows what agents wrote. Their text is not trusted: no HTML is drawn, and no
 * picture is fetched from anywhere.
 */
export default function Markdown({ text, inApp }: Props) {
  const shown = (part: string) => (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      rehypePlugins={[wrapping]}
      components={{
        img: ({ alt }) => <span className="text-mute">[picture: {alt || "no name"}]</span>,
        a: ({ href = "", children }) => {
          const here = inApp?.(href);
          if (here) return <a href={here}>{children}</a>;
          if (!/^https?:\/\//.test(href)) return <span>{children}</span>;
          return (
            <a href={href} target="_blank" rel="noreferrer noopener" title={href}>
              {children}
            </a>
          );
        },
      }}
    >
      {part}
    </ReactMarkdown>
  );
  // Text, the name of a fold and what is inside it, then text again.
  const parts = text.split(FOLD);
  return (
    <div className="prose">
      {parts.map((part, at) => {
        if (at % 3 === 0) return <Fragment key={at}>{shown(part)}</Fragment>;
        if (at % 3 === 2) return null;
        return (
          <details key={at}>
            <summary>{part.replace(/<\/?b>/g, "")}</summary>
            {shown(parts[at + 1] ?? "")}
          </details>
        );
      })}
    </div>
  );
}
