import type { ComponentProps, ReactNode } from "react";
import { ApiError } from "../api/client";
import { Card } from "./Card";
import { Action, Empty, Head, Note } from "./parts";

/** What `useQuery` gives. */
interface From<T> {
  data: T | undefined;
  error: Error | null;
  refetch: () => unknown;
}

interface Props<T> {
  from: From<T>;
  /** Only around a box of its own, such as a Chart: the same title and width as there. */
  title?: string;
  wide?: ComponentProps<typeof Card>["wide"];
  children: (data: T) => ReactNode;
}

/** A part of a page with data of its own: it loads, fails and is tried again without the rest. */
export function Loaded<T>({ from, title, wide, children }: Props<T>) {
  const { data, error } = from;
  const again = (
    <Action small icon="again" onClick={() => void from.refetch()}>
      Try again
    </Action>
  );
  if (data !== undefined) {
    return (
      <>
        {error && (
          <Note tone="bad" title="This may be out of date." acts={again}>
            {error.message}
          </Note>
        )}
        {children(data)}
      </>
    );
  }
  const instead = error ? (
    <Note tone="bad" acts={again}>
      {error.message}
    </Note>
  ) : (
    <p role="status" className="k-quiet">
      Loading…
    </p>
  );
  return title ? (
    <Card title={title} wide={wide}>
      {instead}
    </Card>
  ) : (
    instead
  );
}

interface OneProps<T> extends Pick<Props<T>, "from" | "children"> {
  /** What it is, such as "Item". The page is called so until the thing's own name is there. */
  kind: string;
  /** The page with all of them, such as ["Equipment", "#/equipment"]. */
  above: [title: string, href: string];
}

/** An address with something that can't be an id is refused with 400. To a person it's the same. */
const GONE = [400, 404];

/** The page of one thing, such as /equipment/7. It keeps its title and the way back when the thing can't be shown. */
export function OnePage<T>({ kind, above, from, children }: OneProps<T>) {
  if (from.data !== undefined) {
    return <Loaded from={from}>{children}</Loaded>;
  }
  const gone = from.error instanceof ApiError && GONE.includes(from.error.status);
  return (
    <>
      <Head title={kind} path={[above]} />
      {gone ? (
        <div role="alert">
          <Empty
            icon="search"
            title={`This ${kind.toLowerCase()} isn't there`}
            text="It may have been deleted, or the address isn't right."
          >
            <a className="k-link" href={above[1]}>
              Back to {above[0]}
            </a>
          </Empty>
        </div>
      ) : (
        <Loaded from={from}>{children}</Loaded>
      )}
    </>
  );
}
