import { BUTTON, LOOKS } from "../../components/Button";
import { downloadAddress, openAddress } from "./prototype";

interface Props {
  id: string;
  name: string;
  seen: string;
}

export default function PrototypeLinks({ id, name, seen }: Props) {
  return (
    <div className="flex flex-wrap gap-2">
      <a href={openAddress(id, name, seen)} target="_blank" rel="noopener noreferrer" className={`${BUTTON} ${LOOKS.main}`}>
        Open prototype
        <span aria-hidden="true">↗</span>
        <span className="sr-only">(opens in a new tab)</span>
      </a>
      <a href={downloadAddress(id, name)} download className={`${BUTTON} ${LOOKS.plain}`}>
        Download
      </a>
    </div>
  );
}
