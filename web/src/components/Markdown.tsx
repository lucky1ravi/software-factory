import { Fragment } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { wrapping } from "./wrapping";

interface Props {
  text: string;
  /** Turns a link into an address in this app, or leaves it alone. */
  inApp?: (href: string) => string | null;
  /** The pictures that the server drew for this text, by the name the text gives them. */
  pictures?: Record<string, string>;
}

/** What the server draws itself: a picture that is held in its own address. */
const DRAWN = "data:image/svg+xml;base64,";

/** A long list that the factory folds away in its messages: its name, and what is inside. */
const FOLD = /<details><summary>(.*?)<\/summary>([\s\S]*?)<\/details>/;

/**
 * Shows what agents wrote. Their text is not trusted: no HTML is drawn, and no
 * picture is fetched from anywhere. The only pictures are those that the server drew
 * from a drawing in the text, and the text can only say where one of them stands.
 */
export default function Markdown({ text, inApp, pictures }: Props) {
  const drawn = (name: unknown) => {
    if (typeof name !== "string" || !pictures || !Object.hasOwn(pictures, name)) return null;
    const picture = pictures[name];
    return typeof picture === "string" && picture.startsWith(DRAWN) ? picture : null;
  };
  const shown = (part: string) => (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      rehypePlugins={[wrapping]}
      components={{
        img: ({ alt, src, title }) => {
          const picture = drawn(src);
          if (!picture) return <span className="text-mute">[picture: {alt || "no name"}]</span>;
          // The title says what to see in the drawing, so it stands above it, as in the Word file.
          return (
            <span className="block">
              {alt && <strong className="block">{alt}</strong>}
              {title && <span className="block text-sm text-mute">{title}</span>}
              <img
                src={picture}
                alt={alt || "What the colours mean"}
                className="mt-2 h-auto max-w-full rounded-lg border border-rule bg-white p-2"
              />
            </span>
          );
        },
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
