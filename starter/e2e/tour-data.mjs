/**
 * Made-up records for the pictures of the screens, so that lists aren't empty. When you add
 * a screen, add two or three records for it here, through the app's own API. Never use real
 * people or real data: the pictures are kept with the change.
 */
export async function addRecords(call) {
  await call("POST", "/api/team", {
    name: "Asha Rao",
    email: "asha@example.com",
    temporaryPassword: "temporary words 1",
    role: "MEMBER",
  });
}

/** Screens that the menu doesn't lead to, such as one record's own page: [address, name]. */
export const moreScreens = [];
