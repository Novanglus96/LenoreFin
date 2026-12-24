// Which instance am I on? Asserts against whatever the running backend is
// configured with (INSTANCE_NAME / INSTANCE_COLOR), so it holds both for a
// named deployment and for the default, unnamed one.
import { expect, test } from "@playwright/test";
import { login } from "./auth.js";

let instance;

test.beforeAll(async ({ request }) => {
  const response = await request.get("/api/v1/administration/instance/");
  expect(response.ok()).toBeTruthy();
  instance = await response.json();
});

test("login page and top bar name the instance", async ({ page }) => {
  await page.goto("/login");
  const loginChip = page.getByTestId("instance-chip");

  if (!instance.name) {
    await expect(page.getByRole("button", { name: /sign in/i })).toBeVisible();
    await expect(loginChip).toHaveCount(0);
    await expect(page).toHaveTitle("LenoreFin");
    return;
  }

  await expect(loginChip).toHaveText(instance.name);
  await expect(page).toHaveTitle(`${instance.name} · LenoreFin`);

  await login(page);
  await expect(page.locator("header").getByTestId("instance-chip")).toHaveText(
    instance.name,
  );
  await expect(page).toHaveTitle(`${instance.name} · LenoreFin`);
});
