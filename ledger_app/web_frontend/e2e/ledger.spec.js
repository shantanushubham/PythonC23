import { expect, test } from '@playwright/test';

const password = 'Cedar-Overlook-48!';
const sessionKey = 'ledger.session.v1';
const emailFor = name => `${name}-${crypto.randomUUID().slice(0, 8)}@example.test`;
const balance = page => page.getByRole('region', { name: 'Wallet balance' });
const recent = page => page.locator('.recent');

async function signUp(page, name, email = emailFor(name.toLowerCase())) {
  await page.goto('/');
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('First name').fill(name);
  await page.getByLabel('Email address').fill(email);
  await page.getByLabel('Password', { exact: true }).fill(password);
  await page.getByLabel('Confirm password', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Create account', exact: true }).click();
  await expect(balance(page)).toContainText('₹0.00');
  return email;
}

async function linkBank(page, bankName, number) {
  await page.getByRole('navigation', { name: 'Workspace' }).getByRole('link', { name: 'Bank accounts' }).click();
  await page.getByRole('button', { name: 'Link bank account', exact: true }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Account holder name').fill('Test Account Holder');
  await dialog.getByLabel('Bank name').fill(bankName);
  await dialog.getByLabel('Account number').fill(number);
  await dialog.getByLabel('IFSC code').fill('hdfc0001234');
  await dialog.getByRole('button', { name: 'Link bank account' }).click();
  await expect(page.getByRole('heading', { name: bankName, exact: true })).toBeVisible();
}

async function moneyAction(page, open, submit, amount, values = {}) {
  await page.getByRole('button', { name: open }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Amount (INR)').fill(amount);
  if (values.recipient) await dialog.getByLabel('Recipient wallet ID').fill(values.recipient);
  if (values.note) await dialog.getByLabel('Note (optional)').fill(values.note);
  await dialog.getByRole('button', { name: submit, exact: true }).click();
  return dialog;
}

test('links and edits banks, funds and transfers between two wallets, and records the ledger', async ({ browser, page }) => {
  const other = await browser.newContext({ baseURL: test.info().project.use.baseURL });
  try {
    const recipient = await other.newPage();
    await signUp(recipient, 'Riya');
    const recipientId = (await recipient.locator('.copy-box > span').textContent()).slice(1);
    await signUp(page, 'Maya');
    await linkBank(page, 'Spare Bank', '234567890123');
    await page.getByRole('button', { name: 'Remove', exact: true }).click();
    await page.getByRole('dialog').getByRole('button', { name: 'Remove bank account' }).click();
    await expect(page.getByRole('heading', { name: 'Spare Bank' })).toHaveCount(0);

    await linkBank(page, 'HDFC Bank', '123456789012');
    await page.getByRole('button', { name: 'Edit', exact: true }).click();
    await page.getByRole('dialog').getByLabel('Bank name').fill('HDFC Savings');
    await page.getByRole('dialog').getByRole('button', { name: 'Save changes' }).click();
    await expect(page.getByRole('heading', { name: 'HDFC Savings' })).toBeVisible();
    await expect(page.getByText('123456789012', { exact: true })).toHaveCount(0);

    await page.getByRole('link', { name: 'Overview', exact: true }).click();
    const deposit = await moneyAction(page, /^Add money From/, 'Add to wallet', '100.75', { note: 'Opening deposit' });
    await expect(deposit).toHaveCount(0);
    await expect(balance(page)).toContainText('₹100.75');
    const failed = await moneyAction(page, /^Send money To/, 'Send money', '1000', { recipient: recipientId });
    await expect(failed.getByRole('alert')).toContainText('Insufficient balance');
    await failed.getByRole('button', { name: 'Close dialog' }).click();
    const sent = await moneyAction(page, /^Send money To/, 'Send money', '12.34', { recipient: recipientId, note: 'Shared lunch' });
    await expect(sent).toHaveCount(0);
    await expect(balance(page)).toContainText('₹88.41');
    await recipient.reload();
    await expect(balance(recipient)).toContainText('₹12.34');
    await expect(recent(recipient).getByRole('button', { name: /Money received/ })).toBeVisible();

    await recent(page).getByRole('button', { name: /Money sent/ }).click();
    const detail = page.getByRole('dialog');
    await expect(detail.getByLabel('Note', { exact: true })).toHaveValue('Shared lunch');
    await detail.getByLabel('Note', { exact: true }).fill('Lunch at the market');
    await detail.getByRole('button', { name: 'Save note' }).click();
    await expect(detail.getByRole('button', { name: 'Save note' })).toBeEnabled();
    await detail.getByRole('button', { name: 'Close dialog' }).click();
    await recent(page).getByRole('button', { name: /Money sent/ }).click();
    await expect(detail.getByLabel('Note', { exact: true })).toHaveValue('Lunch at the market');
    await page.keyboard.press('Escape');

    await moneyAction(page, /^Withdraw To/, 'Withdraw funds', '8.41');
    await expect(balance(page)).toContainText('₹80.00');
    await expect(recent(page).getByRole('button', { name: /Bank withdrawal/ })).toBeVisible();
    await expect(recent(page).getByRole('button')).toHaveCount(3);

    await page.getByRole('navigation', { name: 'Workspace' }).getByRole('link', { name: 'Bank accounts' }).click();
    await page.getByRole('button', { name: /Bank deposit.*HDFC Savings/ }).click();
    await expect(detail.getByText('Completed', { exact: true })).toBeVisible();
    await expect(detail.getByText('Opening deposit', { exact: true })).toBeVisible();
    await page.keyboard.press('Escape');
    await page.getByRole('button', { name: 'Remove', exact: true }).click();
    await page.getByRole('dialog').getByRole('button', { name: 'Remove bank account' }).click();
    await expect(page.getByRole('dialog').getByRole('alert')).toContainText('transaction history');
    await page.keyboard.press('Escape');

    await page.getByRole('link', { name: 'Overview', exact: true }).click();
    await expect(recent(page).getByRole('button')).toHaveCount(3);
    // Let any notice from the wallet actions clear from the demo capture.
    const dismiss = page.getByRole('button', { name: 'Dismiss message' });
    if (await dismiss.isVisible()) await dismiss.click();
    await page.screenshot({ path: 'test-results/ledger-overview.png', fullPage: true });
  } finally {
    await other.close();
  }
});

test('refreshes a session once for concurrent reads and manages the account on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await signUp(page, 'Asha');
  const before = await page.evaluate(key => {
    const value = JSON.parse(sessionStorage.getItem(key));
    sessionStorage.setItem(key, JSON.stringify({ ...value, access: 'expired-for-test' }));
    return value.refresh;
  }, sessionKey);
  let renewals = 0;
  page.on('request', request => { if (new URL(request.url()).pathname === '/api/auth/refresh/') renewals++; });
  await page.reload();
  await expect(balance(page)).toContainText('₹0.00');
  expect(renewals).toBe(1);
  expect(await page.evaluate(key => JSON.parse(sessionStorage.getItem(key)).refresh, sessionKey)).not.toBe(before);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);

  await page.getByRole('link', { name: 'Settings' }).click();
  const newEmail = emailFor('profile');
  await page.getByLabel('First name').fill('Asha Updated');
  await page.getByLabel('Email address').fill(newEmail);
  await page.getByRole('button', { name: 'Save profile' }).click();
  await expect(page.getByText('Profile saved.')).toBeVisible();
  const newPassword = 'Sloped-Willow-72!';
  await page.getByLabel('Current password').fill(password);
  await page.getByLabel('New password', { exact: true }).fill(newPassword);
  await page.getByLabel('Confirm new password').fill(newPassword);
  await page.getByRole('button', { name: 'Change password' }).click();
  await expect(page.getByText('Password updated.')).toBeVisible();
  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page.getByRole('heading', { name: 'Welcome back' })).toBeVisible();

  await page.getByLabel('Email address').fill(newEmail);
  await page.getByLabel('Password', { exact: true }).fill(newPassword);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Settings' })).toBeVisible();
  await page.getByRole('button', { name: 'Deactivate account', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Deactivate account', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Welcome back' })).toBeVisible();
  await page.getByLabel('Email address').fill(newEmail);
  await page.getByLabel('Password', { exact: true }).fill(newPassword);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('Invalid email or password');
});

test('paginates the real transaction history newest first', async ({ page }) => {
  await signUp(page, 'Neel');
  await linkBank(page, 'Test Bank', '234567890456');
  const access = await page.evaluate(key => JSON.parse(sessionStorage.getItem(key)).access, sessionKey);
  const headers = { Authorization: `Bearer ${access}` };
  const response = await page.request.get('/api/bank-accounts/', { headers });
  const bank = (await response.json()).results[0];
  for (let i = 1; i <= 21; i++) {
    const deposit = await page.request.post('/api/bank-transactions/', {
      headers, data: { bank_account: bank.id, amount: `${i}.00`, direction: 'deposit', status: i === 21 ? 'pending' : 'completed' },
    });
    expect(deposit.status()).toBe(201);
  }
  await page.getByRole('link', { name: 'Activity', exact: true }).click();
  const rows = page.getByRole('button', { name: /Bank deposit/ });
  await expect(rows).toHaveCount(20);
  await expect(rows.first()).toContainText('₹21.00');
  await expect(rows.first()).toContainText('Pending');
  await expect(rows.first()).not.toContainText('+₹21.00');
  await page.getByRole('button', { name: 'Next', exact: true }).click();
  await expect(rows).toHaveCount(1);
  await expect(rows.first()).toContainText('₹1.00');
  await page.getByRole('button', { name: 'Previous', exact: true }).click();
  await expect(rows).toHaveCount(20);
  await page.goto('/#overview');
  await page.reload();
  await expect(balance(page)).toContainText('₹210.00');
});
