import { useReleases, useTickets } from "../../api/queries";
import type { Summary } from "../../api/types";
import Card from "../../components/Card";
import { usd, when } from "../../format";
import { runLink } from "../../router";
import { byProduct } from "./products";
import Releases from "./Releases";
import StarterFixes from "./StarterFixes";

/** One line for each app: what needs you, how it is, what changed and what it cost. */
export default function Products({ runs }: { runs: Summary[] }) {
  const tickets = useTickets();
  const releases = useReleases();
  const products = byProduct(runs, tickets.data ?? []);
  if (!products.length) return null;
  return (
    <Card title="By product">
      <ul>
        {products.map((product) => (
          <li key={product.name} className="grid gap-x-6 gap-y-1 border-t border-rule py-3 first:border-t-0 sm:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)_6rem] xl:grid-cols-1">
            <div className="min-w-0">
              <h3 className="font-semibold break-words">{product.name}</h3>
              <p className="text-sm">
                {product.faults > 0 ? (
                  <a href="#/alerts" className="font-semibold text-warn underline underline-offset-4">
                    {product.faults === 1 ? "1 open fault" : `${product.faults} open faults`}
                  </a>
                ) : (
                  <span className="text-mute">{tickets.data ? "No open fault" : "Faults not read yet"}</span>
                )}
              </p>
              <Releases of={releases.data?.find((one) => one.name === product.name)} />
              <StarterFixes app={product.name} />
            </div>
            <div className="min-w-0">
              <p>
                {product.next ? (
                  <a href={runLink(product.next.id)} className="font-semibold underline underline-offset-4">
                    Needs you: {product.next.title}
                  </a>
                ) : (
                  <span className="text-mute">Nothing needs you</span>
                )}
              </p>
              <p className="text-sm text-mute">
                {product.open} under way, {product.finished} finished
                {product.lastFinished ? `, the last on ${when(product.lastFinished)}` : ""}
              </p>
            </div>
            <p className="text-mute sm:text-right xl:text-left">
              {usd(product.spentUsd)}
              <span className="sr-only"> used in all</span>
            </p>
          </li>
        ))}
      </ul>
    </Card>
  );
}
