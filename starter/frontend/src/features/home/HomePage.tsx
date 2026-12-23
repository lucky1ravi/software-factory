export function HomePage({ name }: { name: string }) {
  return (
    <div className="space-y-2">
      <h1 className="text-2xl font-semibold">Welcome, {name}</h1>
      <p className="text-soft">The product's first screens go here.</p>
    </div>
  );
}
