interface Props {
  isPrivate: boolean;
  onChange: (isPrivate: boolean) => void;
}

const CHOICES = [
  { isPrivate: false, name: "Public", note: "Anyone on the internet can read its code and documents. GitHub runs its checks free of charge." },
  {
    isPrivate: true,
    name: "Private",
    note: "Only you and the people you add. Choose it for client work and anything confidential. GitHub's checks then use your account's paid minutes, and don't start while its billing has a problem.",
  },
];

/** Who can see the repository that the factory makes for a new app. */
export default function AppVisibility({ isPrivate, onChange }: Props) {
  return (
    <fieldset className="space-y-2">
      <legend className="font-semibold">Who can see its code?</legend>
      {CHOICES.map((choice) => (
        <label key={choice.name} className="flex items-start gap-2">
          <input type="radio" name="app-visibility" checked={isPrivate === choice.isPrivate} onChange={() => onChange(choice.isPrivate)} className="mt-1 w-auto" />
          <span>
            <span className="font-semibold">{choice.name}</span>
            <span className="block text-mute">{choice.note}</span>
          </span>
        </label>
      ))}
      <p className="text-mute">Client work is always made private.</p>
    </fieldset>
  );
}
