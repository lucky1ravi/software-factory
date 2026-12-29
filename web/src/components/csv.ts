/** A list as a file that a spreadsheet opens. */

type Cell = string | number;

const TIME = /^\d{4}-\d\d-\d\dT\d\d:\d\d/;

/** A time as a spreadsheet reads it, on this computer's clock. */
function local(value: string): string {
  const at = new Date(value);
  const two = (n: number) => String(n).padStart(2, "0");
  return `${at.getFullYear()}-${two(at.getMonth() + 1)}-${two(at.getDate())} ${two(at.getHours())}:${two(at.getMinutes())}`;
}

function cell(value: Cell): string {
  if (typeof value === "number") return String(value);
  if (TIME.test(value) && !Number.isNaN(Date.parse(value))) return local(value);
  // A spreadsheet would run a cell that starts like this as a formula.
  const safe = /^[=+\-@\t\r]/.test(value) ? `'${value}` : value;
  return /[",\n\r]/.test(safe) ? `"${safe.replace(/"/g, '""')}"` : safe;
}

export function toCsv(titles: string[], rows: Cell[][]): string {
  return [titles, ...rows].map((row) => row.map(cell).join(",")).join("\r\n") + "\r\n";
}

export function download(name: string, text: string): void {
  // The mark at the start tells Excel that names with accents are UTF-8.
  const url = URL.createObjectURL(new Blob(["\ufeff", text], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${name.replace(/[^\w-]+/g, "-")}-${new Date().toISOString().slice(0, 10)}.csv`;
  link.click();
  URL.revokeObjectURL(url);
}
