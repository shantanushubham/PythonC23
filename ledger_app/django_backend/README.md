# Ledger backend

## Cashback

Successful wallet-to-wallet transfers of ₹20.00 or more have a 1% chance of
crediting the sender's wallet. The award is drawn in whole paise from ₹1.00
through the lesser of ₹100.00 and 5% of the transfer amount, inclusive.
Bank transfers are not eligible.

`POST /api/transactions/` still returns the original transfer. If cashback is
awarded, `GET /api/transactions/` also shows a separate `CASHBACK` entry to the
sender, with `sender_wallet: null` and `receiver_wallet` set to their wallet.
Clients cannot create `CASHBACK` transactions directly.

## Wallet activity

`GET /api/transactions/` returns newest entries first. Use `?type=BANK` to
list only bank movements, including older records. List and detail responses
include read-only `bank_account_id` and `bank_status` (`pending`, `completed`,
or `failed`); both are `null` for entries without a linked bank movement.

For deposits and withdrawals, `POST /api/transactions/` with
`transaction_type: "BANK"`, your `bank_account` ID, and the `amount`. Set
`receiver_wallet` to your wallet ID for a deposit or `sender_wallet` for a
withdrawal; omit the other wallet or set it to `null`. The service creates the
linked `BankTransaction` with status `completed`. There is no separate bank
transaction endpoint. Linked bank accounts are still managed at
`/api/bank-accounts/`.
