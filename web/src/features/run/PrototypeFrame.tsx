interface Props {
  id: string;
  name: string;
  seen: string;
}

/**
 * A screen that an agent built. It runs sealed off: its scripts can't reach the
 * app, your login or the internet.
 */
export default function PrototypeFrame({ id, name, seen }: Props) {
  const address = `/preview/${encodeURIComponent(id)}?name=${encodeURIComponent(name)}&v=${seen}`;
  return (
    <>
      <p className="mb-2 text-mute">A first screen to click through. Its data is made up.</p>
      <iframe title="Prototype" sandbox="allow-scripts" src={address} className="h-[34rem] w-full rounded-xl border border-rule bg-white" />
    </>
  );
}
