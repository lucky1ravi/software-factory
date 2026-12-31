import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { get } from "../api/client";
import type { PageOf } from "../api/types";
import { TableView, USUAL_SIZE, type Chosen, type Look } from "./TableView";

export type { Column } from "./TableView";

interface Props<T> extends Look<T> {
  /** Names the query, for a change that has to load the list again. */
  queryKey: string;
  /** Answers with one page, see PageOf on the server. */
  path: string;
  sort: { by: string; down?: boolean };
}

/**
 * A list that also holds with thousands of entries. The server searches, filters, sorts and
 * cuts it into pages. What somebody chose stands in the address, so that "Back", a reload and
 * a link that is sent to somebody else lead to the same list.
 */
export function DataTable<T extends { id: string | number }>(props: Props<T>) {
  // Another path is another list: nothing of the one before may stand there while it loads.
  return <Table key={props.path} {...props} />;
}

function Table<T extends { id: string | number }>({ queryKey, path, sort, ...look }: Props<T>) {
  const [address, setAddress] = useSearchParams();
  const names = (look.filters ?? []).map((filter) => filter.name);
  const chosen: Chosen = {
    search: address.get("search") ?? "",
    view: address.get("view") ?? look.views?.[0]?.value,
    filters: Object.fromEntries(names.map((name) => [name, address.getAll(name)])),
    sort: address.get("sort") ?? sort.by,
    down: address.has("down") ? address.get("down") === "true" : !!sort.down,
    page: Number(address.get("page")) || 1,
    size: Number(address.get("size")) || USUAL_SIZE,
  };
  const choose = ({ filters, ...change }: Partial<Chosen>) =>
    setAddress(
      (before) => {
        const next = new URLSearchParams(before);
        next.delete("page");
        for (const [name, value] of Object.entries(change)) {
          if (value === "") {
            next.delete(name);
          } else {
            next.set(name, String(value));
          }
        }
        if (filters) {
          names.forEach((name) => next.delete(name));
          Object.entries(filters).forEach(([name, on]) => on.forEach((value) => next.append(name, value)));
        }
        return next;
      },
      { replace: true },
    );
  const asked = new URLSearchParams(address);
  asked.set("sort", chosen.sort);
  asked.set("down", String(chosen.down));
  asked.set("size", String(chosen.size));
  if (chosen.view) {
    asked.set("view", chosen.view);
  }
  const list = useQuery({
    queryKey: [queryKey, path, asked.toString()],
    queryFn: () => get<PageOf<T>>(`${path}?${asked}`),
    placeholderData: keepPreviousData,
  });
  // A page that fails to load leaves the one before it on the screen, with a note.
  const [seen, setSeen] = useState(list.data);
  if (list.data && list.data !== seen) {
    setSeen(list.data);
  }
  return (
    <TableView
      {...look}
      chosen={chosen}
      choose={choose}
      data={list.data ?? seen}
      error={list.error}
      busy={list.isFetching}
      again={() => void list.refetch()}
    />
  );
}
