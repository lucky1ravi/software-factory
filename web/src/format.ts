export const usd = (amount: number): string => `US$${amount.toFixed(2)}`;

export function when(iso: string, now: Date = new Date()): string {
  const then = new Date(iso);
  const minutes = Math.round((now.getTime() - then.getTime()) / 60_000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const day = then.toDateString() === now.toDateString();
  const time = then.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  return day ? `today, ${time}` : `${then.toLocaleDateString([], { day: "numeric", month: "short" })}, ${time}`;
}
