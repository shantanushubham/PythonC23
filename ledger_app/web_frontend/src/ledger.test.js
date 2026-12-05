import assert from 'node:assert/strict';
import test from 'node:test';
import { entryInfo, money, validAmount } from './ledger.js';

test('formats rupees in Indian notation without losing paise or large integer digits', () => {
  assert.equal(money('0.00'), '₹0.00');
  assert.equal(money('123456.78'), '₹1,23,456.78');
  assert.equal(money('9999999999999999.99'), '₹9,99,99,99,99,99,99,999.99');
});

test('validates positive decimal amounts within the backend field limits', () => {
  for (const value of ['1', '0.01', '10.5', '9999999999999999.99']) assert.equal(validAmount(value), true, value);
  for (const value of ['0', '00.00', '1e2', '1.234', '-1', '10000000000000000', '']) assert.equal(validAmount(value), false, value);
});

test('distinguishes rewards, legacy bank movements, and both sides of wallet transfers', () => {
  const entry = (transaction_type, sender_wallet, receiver_wallet) =>
    entryInfo({ transaction_type, sender_wallet, receiver_wallet }, 7);
  assert.equal(entry('CASHBACK', null, 7).kind, 'cashback');
  assert.equal(entry('WALLET', null, 7).kind, 'deposit');
  assert.equal(entry('BANK', 7, null).kind, 'withdrawal');
  assert.equal(entry('WALLET', 7, 8).incoming, false);
  assert.equal(entry('WALLET', 8, 7).incoming, true);
});
