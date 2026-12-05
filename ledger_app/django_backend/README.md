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

`GET /api/transactions/` returns newest entries first. The list includes
`bank_status` for linked bank movements (`pending`, `completed`, or `failed`)
and `null` for entries without an associated bank movement.
