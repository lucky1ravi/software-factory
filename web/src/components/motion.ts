/** Whether this person asked their computer for less movement. */
export const calm = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? true;

/** Moves something out of sight, and then goes on. Without movement it goes on at once. */
export function leave(it: Element | null, to: Keyframe, then: () => void): void {
  if (!it?.animate || calm()) return then();
  it.animate([{}, to], { duration: 150, easing: "ease-in", fill: "forwards" }).finished.then(then, then);
}
