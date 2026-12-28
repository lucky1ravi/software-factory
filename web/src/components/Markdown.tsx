import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface Props {
  text: string;
  /** Turns a link into an address in this app, or leaves it alone. */
  inApp?: (href: string) => string | null;
  /** The address in this app of a picture the factory itself holds, or nothing. */
  picture?: (src: string) => string | null;
}

/**
 * Shows what agents wrote. Their text is not trusted: no HTML is drawn, and no
 * picture is fetched, except one that `picture` finds in this app.
 */
export default function Markdown({ text, inApp, picture }: Props) {
  return (
    <div className="prose">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          img: ({ src, alt }) => {
            const own = typeof src === "string" ? picture?.(src) : null;
            if (own) return <img src={own} alt={alt ?? ""} className="max-w-full rounded-lg border border-rule" />;
            return <span className="text-mute">[picture: {alt || "no name"}]</span>;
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
        {text}
      </ReactMarkdown>
    </div>
  );
}
