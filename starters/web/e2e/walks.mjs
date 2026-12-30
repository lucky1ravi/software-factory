/**
 * A person's way through each screen, in a real browser. When you add or change a screen,
 * add or change a walk for it here: do what the screen is for, and wait for what shows
 * that it worked. A walk starts signed in as the first admin, on the first page, after the
 * records of tour-data.mjs were added. Get to a screen through the menu, as a person does.
 * A step that finds nothing within 10 seconds fails the walk. Never use real people or
 * real data.
 */
export const walks = [
  {
    name: "Add a person",
    async run(page) {
      await page.getByRole("link", { name: "Team" }).click();
      await page.getByRole("button", { name: "Add a person" }).click();
      await page.getByLabel("Name", { exact: true }).fill("Walked In");
      await page.getByLabel("Email", { exact: true }).fill("walked.in@example.com");
      await page.getByLabel("Temporary password").first().fill("temporary words 3");
      await page.getByRole("button", { name: "Add person" }).click();
      await page.getByText("walked.in@example.com").waitFor();
    },
  },
];
