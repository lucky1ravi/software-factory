/**
 * A person's way through the product in a real browser, with an accessibility check of
 * every screen on the way (WCAG 2.2 AA, as far as a program can tell).
 *
 * Needs a running app with a new database, and E2E_EMAIL and E2E_PASSWORD: the first
 * admin's, as in .env. It changes the password, so it runs once per database.
 */
import { createHmac } from "node:crypto";
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

const ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

/** The code an authenticator app would show for this key now (RFC 6238). */
function code(key: string): string {
  let bits = "";
  for (const sign of key) {
    bits += ALPHABET.indexOf(sign).toString(2).padStart(5, "0");
  }
  const bytes = Buffer.from((bits.match(/.{8}/g) ?? []).map((eight) => parseInt(eight, 2)));
  const step = Buffer.alloc(8);
  step.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30_000)));
  const hash = createHmac("sha1", bytes).update(step).digest();
  const start = hash[hash.length - 1]! & 0x0f;
  return String((hash.readUInt32BE(start) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}

async function accessible(page: Page, screen: string) {
  // While something still fades in, its colours are paler than what people read.
  await page.evaluate(() => Promise.allSettled(document.getAnimations().map((one) => one.finished)));
  const found = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
    .analyze();
  const problems = found.violations.map((v) => `${v.id}: ${v.help} (${v.nodes.map((n) => n.target).slice(0, 5).join(", ")})`);
  expect(problems, `accessibility of ${screen}`).toEqual([]);
}

test("the first admin signs in, adds a person and switches them off again", async ({ page }) => {
  const email = process.env.E2E_EMAIL!;
  const password = process.env.E2E_PASSWORD!;

  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  await accessible(page, "sign-in");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Continue" }).click();

  await page.getByLabel("New password").fill(`${password} and mine`);
  await page.getByRole("button", { name: "Save password" }).click();

  const shown = await page.getByText("Or type this key").innerText();
  await accessible(page, "second factor setup");
  await page.getByLabel("Six-digit code").fill(code(shown.split(": ")[1]!.trim()));
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: "Save your recovery codes" })).toBeVisible();
  await accessible(page, "recovery codes");
  await page.getByRole("button", { name: "I have saved them" }).click();
  // Every product has a first page of its own, so only the frame around it is known here.
  await expect(page.getByRole("button", { name: /^Account of/ })).toBeVisible();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await accessible(page, "first page");

  await page.getByRole("button", { name: "Notifications, 0 new" }).click();
  await expect(page.getByRole("dialog").getByText("Nothing yet")).toBeVisible();
  await accessible(page, "notifications panel");
  await page.getByRole("link", { name: "See all notifications" }).click();
  await expect(page.getByRole("heading", { name: "Notifications" })).toBeVisible();
  await accessible(page, "notifications");

  await page.getByRole("button", { name: /^Account of/ }).click();
  await page.getByRole("menuitem", { name: "Your profile" }).click();
  await page.getByLabel("Upload a photo").setInputFiles({
    name: "photo.png",
    mimeType: "image/png",
    // One grey point: the smallest picture there is.
    buffer: Buffer.from(
      "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
      "base64",
    ),
  });
  await expect(page.getByText("Your photo is saved")).toBeVisible();
  await accessible(page, "profile");
  await page.getByRole("button", { name: "Change name" }).click();
  await page.getByLabel("Name", { exact: true }).fill("Priya Nair");
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("button", { name: /Priya Nair/ })).toBeVisible();
  await page.getByRole("button", { name: "Change password" }).click();
  await page.getByLabel("Your password now").fill(`${password} and mine`);
  await page.getByLabel("New password").fill(`${password} once more`);
  await page.getByRole("dialog").getByRole("button", { name: "Change password" }).click();
  await expect(page.getByText("Your password is changed")).toBeVisible();

  await page.getByRole("link", { name: "Team" }).click();
  await expect(page.getByRole("heading", { name: "Team" })).toBeVisible();
  await accessible(page, "team");
  await page.getByRole("button", { name: "Add a person" }).click();
  await page.getByLabel("Name", { exact: true }).fill("Asha Rao");
  await page.getByLabel("Email", { exact: true }).fill("asha@example.com");
  await page.getByLabel("Temporary password").fill("temporary words 1");
  await accessible(page, "add a person");
  // Only a real browser shows whether these lose the text, or send the form.
  await page.goBack();
  await page.getByRole("button", { name: "Keep editing" }).click();
  await page.keyboard.press("Escape");
  await accessible(page, "leaving a form");
  await page.keyboard.press("Enter");
  await expect(page.getByText("Leave without saving?")).toBeHidden();
  await expect(page.getByLabel("Name", { exact: true })).toHaveValue("Asha Rao");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.getByRole("button", { name: "Add person" }).click();
  await expect(page.getByText("asha@example.com")).toBeVisible();

  const more = async (item: string) => {
    await page.getByRole("button", { name: /^More for Asha/ }).click();
    await page.getByRole("menuitem", { name: item }).click();
  };
  await more("Change");
  await page.getByLabel("Name", { exact: true }).fill("Asha Kumari");
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("row", { name: /Asha Kumari/ })).toBeVisible();
  await more("Reset sign-in");
  await page.getByLabel("Temporary password").fill("temporary words 2");
  await accessible(page, "reset sign-in");
  await page.getByRole("button", { name: "Reset sign-in" }).click();
  await expect(page.getByText("The sign-in of Asha Kumari is reset")).toBeVisible();
  await more("Switch off");
  await accessible(page, "switch off");
  await page.getByRole("dialog").getByRole("button", { name: "Switch off" }).click();
  await expect(page.getByRole("cell", { name: "Switched off" })).toBeVisible();

  await page.getByRole("link", { name: "History" }).click();
  await expect(page.getByText(/switched off a user/i)).toBeVisible();
  await accessible(page, "history");

  await page.getByRole("button", { name: /^Account of/ }).click();
  await page.getByRole("menuitem", { name: "Sign out" }).click();
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
});
