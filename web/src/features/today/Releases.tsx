import type { AppReleases, Release } from "../../api/types";
import { when } from "../../format";

const PLACES = [
  ["staging", "Staging"],
  ["production", "Production"],
] as const;

function says(release: Release): string {
  const runs = release.version ? `${release.version}, ${when(release.at)}` : "nothing yet";
  const signed = release.uat ? `, UAT ${release.uat}` : "";
  const newer = release.newer ? `. A newer release ${release.newer === "failed" ? "failed" : "is under way"}` : "";
  return `${runs}${signed}${newer}`;
}

/** What the app runs on staging and production. Nothing for an app that can't be released. */
export default function Releases({ of }: { of: AppReleases | undefined }) {
  if (!of) return null;
  const places = PLACES.flatMap(([key, title]) => {
    const release = of.where?.[key];
    return release ? [{ title, release }] : [];
  });
  if (!places.length) {
    const none = !of.readable ? "Releases can't be read" : of.unknown ? "Releases aren't recorded here" : "Not released yet";
    return <p className="text-sm text-mute">{none}</p>;
  }
  return (
    <ul className="text-sm text-mute">
      {places.map(({ title, release }) => (
        <li key={title} className="break-words">
          {title}: {says(release)}
        </li>
      ))}
    </ul>
  );
}
