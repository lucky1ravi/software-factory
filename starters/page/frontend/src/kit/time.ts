const MINUTE = 60;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;
const WEEK = 7 * DAY;

const near = new Intl.RelativeTimeFormat(undefined, { numeric: "auto" });

/** Day and time, in the person's own language and time zone. */
export function moment(when: string): string {
  return new Date(when).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

/** How long ago, in words. After a week the date says more. */
export function ago(when: string, now = Date.now()): string {
  // The clock of a computer may be behind the server's: nothing happened in the future.
  const seconds = Math.max(0, Math.round((now - Date.parse(when)) / 1000));
  if (seconds < MINUTE) {
    return "just now";
  }
  if (seconds < HOUR) {
    return near.format(-Math.floor(seconds / MINUTE), "minute");
  }
  if (seconds < DAY) {
    return near.format(-Math.floor(seconds / HOUR), "hour");
  }
  if (seconds < WEEK) {
    return near.format(-Math.floor(seconds / DAY), "day");
  }
  return new Date(when).toLocaleDateString(undefined, { dateStyle: "medium" });
}
