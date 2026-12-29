import { useHome } from "../../api/queries";
import Band from "../../components/Band";
import Body from "../../components/Body";
import DataTable, { type Filter } from "../../components/DataTable";
import Loading from "../../components/Loading";
import type { Summary } from "../../api/types";
import { appsOf } from "../today/products";
import { KIND_FILTER, RUN_COLUMNS, runWords, STATE_FILTER } from "./runs";

export default function RequestsPage() {
  const home = useHome();
  if (!home.data) return <Loading error={home.error} />;
  const { runs } = home.data;
  const products: Filter<Summary> = {
    key: "product",
    label: "Product",
    options: [...new Set(runs.flatMap(appsOf))].sort().map((name) => ({ value: name, label: name })),
    match: (run, value) => appsOf(run).includes(value),
  };
  return (
    <>
      <Band title="Requests" note="Everything that was asked of the factory." />
      <Body>
        <DataTable
          name="requests"
          rows={runs}
          columns={RUN_COLUMNS}
          id={(run) => run.id}
          words={runWords}
          filters={[STATE_FILTER, KIND_FILTER, products]}
          start={{ key: "started", down: true }}
          empty="No requests yet."
        />
      </Body>
    </>
  );
}
