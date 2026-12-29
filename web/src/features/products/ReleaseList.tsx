import { useReleaseHistory } from "../../api/queries";
import type { PastRelease } from "../../api/types";
import Card from "../../components/Card";
import DataTable, { type Column, type Filter } from "../../components/DataTable";
import Loading from "../../components/Loading";
import { when } from "../../format";

const PLACES = { staging: "Staging", production: "Production" };
const RESULTS = { released: "Released", failed: "Failed", "not released": "Not released", "under way": "Under way" };
const link = "underline underline-offset-4";

const columns = (repo: string): Column<PastRelease>[] => [
  { key: "at", title: "When", sort: (one) => one.at, show: (one) => when(one.at) },
  { key: "environment", title: "Where", sort: (one) => one.environment, text: (one) => PLACES[one.environment], show: (one) => PLACES[one.environment] },
  {
    key: "version",
    title: "Version",
    text: (one) => one.sha,
    show: (one) => (
      <a href={`https://github.com/${repo}/commit/${one.sha}`} target="_blank" rel="noreferrer" className={link}>
        {one.version}
      </a>
    ),
  },
  {
    key: "result",
    title: "Result",
    sort: (one) => one.result,
    text: (one) => RESULTS[one.result],
    show: (one) => <span className={one.result === "failed" ? "font-semibold text-warn" : ""}>{RESULTS[one.result]}</span>,
  },
  { key: "uat", title: "UAT", text: (one) => one.uat, show: (one) => (one.uat ? one.uat : "") },
  {
    key: "run",
    title: "Record",
    text: (one) => one.url,
    show: (one) =>
      one.url ? (
        <a href={one.url} target="_blank" rel="noreferrer" className={link}>
          Open on GitHub
        </a>
      ) : (
        ""
      ),
  },
];

const options = (from: Record<string, string>) => Object.entries(from).map(([value, label]) => ({ value, label }));

const FILTERS: Filter<PastRelease>[] = [
  { key: "environment", label: "Where", options: options(PLACES), match: (one, value) => one.environment === value },
  { key: "result", label: "Result", options: options(RESULTS), match: (one, value) => one.result === value },
];

/** Every release of one product, as its own release runs on GitHub tell it. */
export default function ReleaseList({ product }: { product: string }) {
  const history = useReleaseHistory(product);
  if (!history.data) return <Loading error={history.error} />;
  const { readable, releasable, unknown, more, repo, rows } = history.data;
  const none = !readable
    ? "This product's releases can't be read. The token may not be allowed to see its repository."
    : !releasable
      ? "The factory can't release this product yet."
      : unknown
        ? "This product was made before releases were named, so its history isn't known."
        : "";
  if (none) return <Card><p className="text-mute">{none}</p></Card>;
  return (
    <>
      <DataTable
        name={`releases:${product}`}
        rows={rows}
        columns={columns(repo)}
        id={(one) => `${one.at} ${one.environment} ${one.sha} ${one.url}`}
        words={(one) => `${one.sha} ${one.version} ${one.environment} ${one.result}`}
        filters={FILTERS}
        start={{ key: "at", down: true }}
        empty="Not released yet."
      />
      <p className="text-sm text-mute">
        {more ? "Only the newest 500 releases are read. " : ""}This comes from GitHub's record of release runs, so releases older
        than GitHub keeps aren't listed.
      </p>
    </>
  );
}
