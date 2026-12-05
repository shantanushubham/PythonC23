const digits = new Intl.NumberFormat('en-IN');
const shortDate = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium' });
const fullDate = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' });

// Keep Django's decimal strings exact; supported amounts can exceed JS's safe integers.
export function money(value) {
  const [whole, fraction = ''] = String(value).split('.');
  return `₹${digits.format(BigInt(whole))}.${fraction.padEnd(2, '0')}`;
}

export const date = (value, withTime = false) => (withTime ? fullDate : shortDate).format(new Date(value));
export const titleCase = value => value ? value[0].toUpperCase() + value.slice(1) : '';
export const bankLabel = bank => `${bank.bank_name} · •••• ${bank.account_number.slice(-4)}`;
export const displayName = user => [user.first_name, user.last_name].filter(Boolean).join(' ') || user.email;

export function entryInfo(row, walletId) {
  if (row.transaction_type === 'CASHBACK') {
    return { kind: 'cashback', label: 'Cashback reward', subtitle: 'Wallet credit', incoming: true };
  }
  // Older bank movements may have been stored with the default WALLET type.
  if (row.direction || row.transaction_type === 'BANK' || row.sender_wallet == null || row.receiver_wallet == null) {
    return row.direction === 'deposit' || row.sender_wallet == null
      ? { kind: 'deposit', label: 'Bank deposit', subtitle: 'Bank → wallet', incoming: true }
      : { kind: 'withdrawal', label: 'Bank withdrawal', subtitle: 'Wallet → bank', incoming: false };
  }
  return row.sender_wallet === walletId
    ? { kind: 'sent', label: 'Money sent', subtitle: `To wallet #${row.receiver_wallet}`, incoming: false }
    : { kind: 'received', label: 'Money received', subtitle: `From wallet #${row.sender_wallet}`, incoming: true };
}

export const amountPattern = '[0-9]{1,16}([.][0-9]{1,2})?';

export function validAmount(value) {
  return new RegExp(`^${amountPattern}$`).test(value) && /[1-9]/.test(value);
}
