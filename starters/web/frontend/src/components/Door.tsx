import type { ReactNode } from "react";
import { Icon } from "../kit/parts";

const PRODUCT = document.title || "Product";
/** What people read beside the sign-in. Say in one sentence what this product does for them. */
const PROMISE = "Everything your team works on, in one place";
const POINTS = [
  "Sign-in with a second step, so that a stolen password isn't enough",
  "Your company's data is only seen by your company",
  "Works on your computer and on your phone",
];

interface Props {
  title: string;
  text?: ReactNode;
  children: ReactNode;
}

/** The page before somebody is signed in. On a phone only the form is shown. */
export function Door({ title, text, children }: Props) {
  return (
    <div className="k-app">
      <div className="k-door">
        <section>
          <main className="k-box">
            <div className="k-logo">
              <span className="k-mark">{[...PRODUCT][0]}</span>
              <div>{PRODUCT}</div>
            </div>
            <div>
              <h1>{title}</h1>
              {text && <p>{text}</p>}
            </div>
            {children}
          </main>
        </section>
        <aside>
          <h2>{PROMISE}</h2>
          <ul className="door-points">
            {POINTS.map((point) => (
              <li key={point}>
                <Icon name="check" size={18} />
                {point}
              </li>
            ))}
          </ul>
        </aside>
      </div>
    </div>
  );
}
