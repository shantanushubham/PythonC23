from decimal import Decimal

from django.db import transaction as db_transaction
from rest_framework.exceptions import ValidationError

from bank_account.models import BankTransaction
from wallets.models import Wallet

from .models import Transaction


def _deduct_from_wallet(wallet, amount: Decimal):
    if wallet.balance < amount:
        raise ValidationError({"amount": "Insufficient balance in the wallet."})
    wallet.balance -= amount
    wallet.save(update_fields=["balance", "updated_at"])


def _apply_transfer(
    sender,
    receiver,
    amount: Decimal,
    bank_account=None,
    transaction_type=Transaction.TransactionType.WALLET_TXN,
):

    if transaction_type == Transaction.TransactionType.WALLET_TXN:
        if sender.balance < amount:
            raise ValidationError(
                {"amount": "Insufficient balance in the sender wallet."}
            )
        _deduct_from_wallet(sender, amount)
        receiver.balance += amount
        receiver.save(update_fields=["balance", "updated_at"])

    elif transaction_type == Transaction.TransactionType.BANK_TXN:
        if sender is None:  # Bank -> Wallet
            receiver.balance += amount
            receiver.save(update_fields=["balance", "updated_at"])

            # A network call to Bank Servers will happen here
            BankTransaction.objects.create(
                bank_account=bank_account,
                amount=amount,
                transaction_type=transaction_type,
                direction=BankTransaction.Direction.DEPOSIT,
                status=BankTransaction.Status.COMPLETED,
            )
        else:  # Wallet -> Bank
            _deduct_from_wallet(sender, amount)
            sender.save(update_fields=["balance", "updated_at"])

            # A network call to Bank Servers will happen here
            BankTransaction.objects.create(
                bank_account=bank_account,
                amount=amount,
                transaction_type=transaction_type,
                direction=BankTransaction.Direction.WITHDRAWAL,
                status=BankTransaction.Status.COMPLETED,
            )


@db_transaction.atomic
def create_transaction(
    *,
    sender_wallet,
    receiver_wallet,
    amount,
    remarks=None,
    bank_account=None,
    transaction_type=Transaction.TransactionType.WALLET_TXN,
):
    """
    Create a transfer.
    """

    _apply_transfer(
        sender_wallet, receiver_wallet, amount, bank_account, transaction_type
    )

    return Transaction.objects.create(
        sender_wallet=sender_wallet,
        receiver_wallet=receiver_wallet,
        amount=amount,
        remarks=remarks,
        bank_account=bank_account,
        transaction_type=transaction_type,
    )
