from decimal import Decimal
import uuid

from django.db import transaction as db_transaction
from rest_framework.exceptions import ValidationError

from bank_account.models import BankAccount, BankTransaction
from cashback.models import CashbackTransaction
from cashback.services import draw_cashback
from tasks import send_transaction_notification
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


def _maybe_credit_cashback(sender: Wallet, transfer_amount: Decimal):
    cashback = draw_cashback(transfer_amount)
    if cashback is None:
        return

    _add_to_wallet(sender, cashback)
    txn = Transaction.objects.create(
        receiver_wallet=sender,
        amount=cashback,
        transaction_type=Transaction.TransactionType.CASHBACK_TXN,
    )
    CashbackTransaction.objects.create(transaction=txn)


def _send_transaction_notification(
    transaction_id: uuid.UUID, sender_email: str, receiver_email: str, amount: Decimal
) -> None:
    if sender_email is not None:
        __send_transaction_notification(
            transaction_id,
            sender_email,
            f"You have a debit of amount {amount} from your wallet.",
        )
    if receiver_email is not None:
        __send_transaction_notification(
            transaction_id,
            receiver_email,
            f"You have a credit of amount {amount} to your wallet.",
        )


def __send_transaction_notification(
    transaction_id: uuid.UUID, email: str, message: str
) -> None:
    send_transaction_notification.delay(transaction_id, email, message)


@db_transaction.atomic
def create_transaction(
    *,
    sender_wallet: Wallet | None,
    receiver_wallet: Wallet | None,
    amount: Decimal,
    remarks: str | None = None,
    bank_account: BankAccount | None = None,
    transaction_type: Transaction.TransactionType = Transaction.TransactionType.WALLET_TXN,
):
    """
    Create a transfer.
    """

    if transaction_type not in (
        Transaction.TransactionType.WALLET_TXN,
        Transaction.TransactionType.BANK_TXN,
    ):
        raise ValidationError(
            {"transaction_type": "Only wallet and bank transfers can be requested."}
        )

    # # Serializers resolve wallets before this transaction starts. Lock and reread
    # # their balances in a consistent order before moving money or awarding cashback.

    # INTENTIONAL REMOVAL: We havent studied this part yet.
    # wallet_ids = [wallet.pk for wallet in (sender_wallet, receiver_wallet) if wallet is not None]
    # locked_wallets = {
    #     wallet.pk: wallet
    #     for wallet in Wallet.objects.select_for_update().filter(pk__in=wallet_ids).order_by("pk")
    # }
    # if sender_wallet is not None:
    #     sender_wallet = locked_wallets[sender_wallet.pk]
    # if receiver_wallet is not None:
    #     receiver_wallet = locked_wallets[receiver_wallet.pk]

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
    else:
        _maybe_credit_cashback(sender_wallet, amount)

    sender_email = sender_wallet.user.email if sender_wallet is not None else None
    receiver_email = receiver_wallet.user.email if receiver_wallet is not None else None

    if receiver_wallet is not None:
        db_transaction.on_commit(
            lambda: _send_transaction_notification(
                txn.pk, receiver_email, sender_email, amount
            ),
            robust=True,
        )
    return txn

