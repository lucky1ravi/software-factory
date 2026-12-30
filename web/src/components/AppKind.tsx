interface Props {
  value: string;
  onChange: (kind: string) => void;
}

const KINDS = [
  { id: "page", name: "One web page, no server", note: "Calculators and tools that keep nothing. Costs next to nothing to run." },
  { id: "web", name: "Web app with sign-in and a database", note: "People sign in and data is kept. Running it on AWS costs about US$70 a month or more." },
  {
    id: "android",
    name: "Android app for phones",
    note: "Keeps its data on the phone, with no server. GitHub builds a file you can try on a phone. Putting it in a store is your step.",
  },
  {
    id: "any",
    name: "Something else: a service, a job, an integration or another kind",
    note: "The factory writes the first project in the language your request needs. You merge it before anything is built on it. It is not put online by itself.",
  },
];

/** Which safe start a new app is made from. The design document says what it needs. */
export default function AppKind({ value, onChange }: Props) {
  return (
    <fieldset className="space-y-2">
      <legend className="font-semibold">What kind of app?</legend>
      {KINDS.map((kind) => (
        <label key={kind.id} className="flex cursor-pointer items-start gap-2.5">
          <input type="radio" name="app-kind" value={kind.id} checked={value === kind.id} onChange={() => onChange(kind.id)} className="mt-0.5" />
          <span>
            <span className="font-semibold">{kind.name}</span>
            <span className="block text-mute">{kind.note}</span>
          </span>
        </label>
      ))}
    </fieldset>
  );
}
