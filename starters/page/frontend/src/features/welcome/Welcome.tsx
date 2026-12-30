import { Empty, Head } from "../../kit/parts";

/** A placeholder. The first feature replaces it. */
export function Welcome() {
  return (
    <>
      <Head title="Welcome" text="What you type here stays in this browser." />
      <section className="k-card" aria-label="First feature">
        <Empty icon="layers" title="This product is new" text="Its first feature comes next." />
      </section>
    </>
  );
}
