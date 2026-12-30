/**
 * Made-up records for the pictures of the screens, so that lists aren't empty. When you add
 * a screen, add two or three records for it here, through the app's own API. Never use real
 * people or real data: the pictures are kept with the change.
 *
 * In every list, make one record as long as its fields allow, in one word. The tour then
 * sees whether a long value pushes a phone screen sideways.
 */
export async function addRecords(call) {
  await call("POST", "/api/team", {
    name: "Asha Rao",
    email: "asha@example.com",
    temporaryPassword: "temporary words 1",
    role: "MEMBER",
  });
  await call("POST", "/api/team", {
    name: "Longname".repeat(12),
    email: `${"long".repeat(15)}@example.com`,
    temporaryPassword: "temporary words 2",
    role: "MEMBER",
  });
}

/** Screens that the menu doesn't lead to, such as one record's own page: [address, name]. */
export const moreScreens = [
  ["#/profile", "Your profile"],
  ["#/notifications", "Notifications"],
];
