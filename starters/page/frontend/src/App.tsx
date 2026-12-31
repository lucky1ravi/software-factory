import { ErrorBoundary } from "./ErrorBoundary";
import { Welcome } from "./features/welcome/Welcome";
import { Frame, type Place } from "./kit/Frame";
import { Kit } from "./kit/Kit";
import { usePlace } from "./kit/place";
import { PRODUCT, SIGN } from "./product";

/** The pages of the product. The menu appears with the second one. */
const PLACES: Place[] = [{ to: "/", title: "Home", icon: "home" }];

export function App() {
  const now = usePlace();
  return (
    <ErrorBoundary>
      <Kit>
        <Frame product={PRODUCT} sign={SIGN} places={PLACES} now={now}>
          <ErrorBoundary key={now}>
            <Welcome />
          </ErrorBoundary>
        </Frame>
      </Kit>
    </ErrorBoundary>
  );
}
