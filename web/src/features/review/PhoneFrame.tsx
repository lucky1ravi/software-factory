import type { RunDocument } from "../../api/types";
import { newPrototype, openAddress } from "../run/prototype";

interface Props {
  id: string;
  documents: RunDocument[];
  seen: string;
  /** Which screen of the prototype. Without it, the first one. */
  screen?: string;
}

const LINK = "font-semibold underline underline-offset-4";

/** The prototype itself in the size of a phone. It can be used right here. */
export default function PhoneFrame({ id, documents, seen, screen }: Props) {
  const page = newPrototype(documents);
  if (!page) return null;
  const address = `${openAddress(id, page.name, seen)}${screen ? `#${encodeURIComponent(screen)}` : ""}`;
  const open = (words: string) => (
    <a href={address} target="_blank" rel="noopener noreferrer" className={LINK}>
      {words} <span aria-hidden="true">↗</span>
      <span className="sr-only">(opens in a new tab)</span>
    </a>
  );
  return (
    <aside aria-label="Prototype">
      <div className="hidden lg:block">
        <div className="h-[34rem] w-[18.5rem] overflow-hidden rounded-[2rem] border-8 border-[color:light-dark(#1b2433,#2a3855)] bg-white">
          {/* As wide as a real phone, and then drawn smaller to fit. */}
          <iframe
            key={address}
            src={address}
            title="The prototype, with made-up data"
            loading="lazy"
            className="h-[45.2rem] w-[24rem] origin-top-left scale-[0.73]"
          />
        </div>
        <p className="mt-2 text-center text-sm text-mute">You can click in it. {open("Open it large")}</p>
      </div>
      {/* A phone is too narrow for a phone in it. */}
      {screen && <p className="lg:hidden">{open("See it in the prototype")}</p>}
    </aside>
  );
}
