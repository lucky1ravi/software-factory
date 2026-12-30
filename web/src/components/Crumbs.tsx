import { useEffect, useState } from "react";

import { useHomeRuns, useRun } from "../api/queries";
import { isRun, productLink, runLink, type Route } from "../router";
import { placeOf } from "./places";
import Icon from "./Icon";

/** A page that leads to requests. */
export interface From {
  page: Route["page"];
  href: string;
  label: string;
}

const KEPT = "came-from";
const REQUESTS: From = { page: "requests", href: "#/requests", label: "Requests" };

function listOf(route: Route): From | null {
  if (route.page === "product") return { page: "products", href: productLink(route.name, route.tab), label: route.name };
  const place = placeOf(route.page === "connect" ? "products" : route.page);
  return place ? { page: place.page, href: place.href, label: place.label } : null;
}

function kept(): From {
  try {
    return (JSON.parse(sessionStorage.getItem(KEPT) ?? "null") as From | null) ?? REQUESTS;
  } catch {
    return REQUESTS;
  }
}

/** Where a person came from, so that the way back from a request leads there again. */
export function useFrom(route: Route): From {
  const here = listOf(route);
  const [from, setFrom] = useState<From>(() => here ?? kept());
  const { page, href, label } = here ?? from;
  useEffect(() => {
    setFrom({ page, href, label });
    try {
      sessionStorage.setItem(KEPT, JSON.stringify({ page, href, label }));
    } catch {
      // Then the way back leads to the last page of this visit.
    }
  }, [page, href, label]);
  return here ?? from;
}

/** The name of the request, from the first place that knows it. */
function RunName({ id }: { id: string }) {
  const listed = useHomeRuns().find((run) => run.id === id);
  const { title } = useRun(id).data?.detail.summary ?? listed ?? { title: `Request ${Number.parseInt(id, 10) || id}` };
  return <>{title}</>;
}

/** Where you are, and the way back. */
export default function Crumbs({ route, from }: { route: Route; from: From }) {
  const trail: { key: string; label: React.ReactNode; href?: string }[] = [];
  if (isRun(route)) {
    trail.push({ key: "from", label: from.label, href: from.href }, { key: route.id, label: <RunName id={route.id} />, href: runLink(route.id) });
  } else if (route.page === "product") {
    trail.push({ key: "products", label: "Products", href: "#/products" }, { key: route.name, label: route.name });
  } else if (route.page === "connect") {
    trail.push({ key: "products", label: "Products", href: "#/products" }, { key: "connect", label: "Connect an app" });
  } else {
    trail.push({ key: route.page, label: route.page === "new" ? "New request" : placeOf(route.page)?.label });
  }
  return (
    <nav aria-label="Where you are" className="min-w-0 flex-1">
      <ol className="flex items-center gap-1 text-sm">
        {trail.map((one, at) => (
          <li key={one.key} className={`flex items-center gap-1 ${at === trail.length - 1 ? "min-w-0" : "shrink-0"}`}>
            {at > 0 && <Icon name="right" size={14} className="text-mute" />}
            {one.href ? (
              <a href={one.href} className={`truncate rounded-md px-1.5 py-1 hover:bg-soft hover:text-ink ${at === trail.length - 1 ? "font-semibold" : "text-mute"}`}>
                {one.label}
              </a>
            ) : (
              <span className="truncate px-1.5 font-semibold">{one.label}</span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}
