import { useProducts } from "../../api/queries";
import type { Summary } from "../../api/types";
import Band from "../../components/Band";
import Body from "../../components/Body";
import DataTable, { type Filter } from "../../components/DataTable";
import { KIND_FILTER, RUN_COLUMNS, STATE_FILTER, useRunPages } from "./runs";

export default function RequestsPage() {
  const source = useRunPages();
  const names = (useProducts().data ?? []).map((product) => product.name).sort();
  const products: Filter<Summary> = {
    key: "product",
    label: "Product",
    options: names.map((name) => ({ value: name, label: name })),
  };
  return (
    <>
      <Band title="Requests" note="Everything that was asked of the factory." />
      <Body>
        <DataTable
          name="requests"
          source={source}
          columns={RUN_COLUMNS}
          id={(run) => run.id}
          words={() => ""}
          filters={[{ key: "whose", label: "Whose", options: [{ value: "mine", label: "Mine" }] }, STATE_FILTER, KIND_FILTER, products]}
          start={{ key: "started", down: true }}
          empty="No requests yet."
        />
      </Body>
    </>
  );
}
