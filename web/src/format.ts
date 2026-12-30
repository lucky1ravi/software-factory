export const usd = (amount: number): string =>
  `US$${amount.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

/** "claude-sonnet-5-6" reads as "Sonnet 5.6". Any other name is left as it is. */
export function modelName(id: string): string {
  const parts = /^claude-([a-z]+)-(\d+)-(\d+)$/.exec(id);
  if (!parts) return id;
  const [, family = "", major, minor] = parts;
  return `${family.charAt(0).toUpperCase()}${family.slice(1)} ${major}.${minor}`;
}

export function when(iso: string, now: Date = new Date()): string {
  const then = new Date(iso);
  const minutes = Math.round((now.getTime() - then.getTime()) / 60_000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const day = then.toDateString() === now.toDateString();
  const time = then.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  return day ? `today, ${time}` : `${then.toLocaleDateString([], { day: "numeric", month: "short" })}, ${time}`;
}

export const many = (count: number, one: string, more = `${one}s`) => `${count} ${count === 1 ? one : more}`;
