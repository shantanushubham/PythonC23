from decimal import Decimal

from django.db import transaction as db_transaction
from rest_framework.exceptions import ValidationError

from bank_account.models import BankAccount, BankTransaction
from wallets.models import Wallet

from .models import Transaction


def _deduct_from_wallet(wallet, amount: Decimal):
    if wallet.balance < amount:
        raise ValidationError({"amount": "Insufficient balance in the wallet."})
    wallet.balance -= amount
    wallet.save(update_fields=["balance", "updated_at"])


def _add_to_wallet(wallet, amount: Decimal):
    wallet.balance += amount
    wallet.save(update_fields=["balance", "updated_at"])


def _apply_bank_txn(sender, receiver, amount: Decimal):
    if sender is None:  # Bank -> Wallet
        _add_to_wallet(receiver, amount)
        # A network call to Bank Servers will happen here
        return BankTransaction.Direction.DEPOSIT
    else:  # Wallet -> Bank
        _deduct_from_wallet(sender, amount)
        # A network call to Bank Servers will happen here
        return BankTransaction.Direction.WITHDRAWAL


def _apply_transfer(sender, receiver, amount: Decimal):
    _deduct_from_wallet(sender, amount)
    _add_to_wallet(receiver, amount)


@db_transaction.atomic
def create_transaction(
    *,
    sender_wallet: Wallet,
    receiver_wallet: Wallet,
    amount: Decimal,
    remarks: str | None = None,
    bank_account: BankAccount | None = None,
    transaction_type: Transaction.TransactionType = Transaction.TransactionType.WALLET_TXN,
):
    """
    Create a transfer.
    """

    if transaction_type == Transaction.TransactionType.WALLET_TXN:
        _apply_transfer(sender_wallet, receiver_wallet, amount)

    txn = Transaction.objects.create(
        sender_wallet=sender_wallet,
        receiver_wallet=receiver_wallet,
        amount=amount,
        remarks=remarks,
        transaction_type=transaction_type,
    )

    if transaction_type == Transaction.TransactionType.BANK_TXN:
        bank_txn_direction = _apply_bank_txn(sender_wallet, receiver_wallet, amount)
        BankTransaction.objects.create(
            transaction=txn,
            bank_account=bank_account,
            direction=bank_txn_direction,
            status=BankTransaction.Status.COMPLETED,
        )

    return txn
