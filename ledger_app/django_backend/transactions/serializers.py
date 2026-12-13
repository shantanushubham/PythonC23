import logging
from typing import override

from rest_framework import serializers

from bank_account.models import BankAccount

from .models import Transaction
from .services import create_transaction

logger = logging.getLogger(__name__)


class TransactionBankMetadataSerializer(serializers.ModelSerializer):
    bank_account_id = serializers.IntegerField(
        source="bank_transaction.bank_account_id", read_only=True, allow_null=True
    )
    bank_status = serializers.CharField(
        source="bank_transaction.status", read_only=True, allow_null=True
    )


class TransactionSerializer(TransactionBankMetadataSerializer):

    bank_account = serializers.PrimaryKeyRelatedField(
        queryset=BankAccount.objects.all(),
        required=False,
        allow_null=True,
        default=None,
        write_only=True,
    )

    transaction_type = serializers.ChoiceField(
        choices=Transaction.TransactionType.choices,
        default=Transaction.TransactionType.WALLET_TXN,
    )

    class Meta:
        model = Transaction
        fields = (
            "txn_id",
            "sender_wallet",
            "receiver_wallet",
            "amount",
            "remarks",
            "created_at",
            "updated_at",
            "transaction_type",
            "bank_account",
            "bank_account_id",
            "bank_status",
        )
        read_only_fields = ("txn_id", "created_at", "updated_at")

    def __get_sender_and_receiver_user(self, attrs):
        """
        Get the sender and receiver user from the attributes.

        Args:
            attrs: The attributes of the serializer.

        Returns:
            A tuple of the sender and receiver user.
        """
        sender_user = None
        receiver_user = None

        if attrs.get("sender_wallet", None) is not None:
            sender_user = attrs.get("sender_wallet").user
        if attrs.get("receiver_wallet", None) is not None:
            receiver_user = attrs.get("receiver_wallet").user

        return (sender_user, receiver_user)

    def validate_amount(self, value):
        if value <= 0:
            logger.error(f"action=validate_amount, amount={value}, status=error")
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_transaction_type(self, value):
        if value == Transaction.TransactionType.CASHBACK_TXN:
            logger.error(
                f"action=validate_transaction_type, transaction_type={value}, status=error"
            )
            raise serializers.ValidationError("Cashback is awarded automatically.")
        return value

    def my_bank_txn_validator(self, attrs, request_user, sender_user, receiver_user):

        if attrs.get("sender_wallet") is None and attrs.get("receiver_wallet") is None:
            logger.error(
                f"action=validate_bank_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError("Sender or receiver wallet is required.")

        if (
            attrs.get("sender_wallet") is not None
            and attrs.get("receiver_wallet") is not None
        ):
            logger.error(
                f"action=validate_bank_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError(
                "Sender and receiver wallet cannot be both provided for bank transaction."
            )

        if sender_user != request_user and receiver_user != request_user:
            logger.error(
                f"action=validate_bank_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError(
                "You must be the sender or receiver of the bank transaction."
            )

        provided_bank_account = attrs.get("bank_account")
        if provided_bank_account is None:
            logger.error(
                f"action=validate_bank_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError(
                "Bank account is required for bank transaction."
            )
        if provided_bank_account.user != request_user:
            logger.error(
                f"action=validate_bank_transaction, user_id={request_user.id}, bank_account_id={provided_bank_account.id}, status=error"
            )
            raise serializers.ValidationError("You can only use your own bank account.")

    def my_wallet_txn_validator(self, attrs, request_user, sender_user, receiver_user):
        if attrs.get("sender_wallet") is None or attrs.get("receiver_wallet") is None:
            logger.error(
                f"action=validate_wallet_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError(
                "Sender and receiver wallet are required."
            )

        if sender_user != request_user:
            logger.error(
                f"action=validate_wallet_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError("You can only use your own wallet.")

        if sender_user == receiver_user:
            logger.error(
                f"action=validate_wallet_transaction, user_id={request_user.id}, status=error"
            )
            raise serializers.ValidationError("Sender and receiver cannot be the same.")

        if attrs.get("sender_wallet").balance < attrs.get("amount"):
            logger.error(
                f"action=validate_wallet_transaction, user_id={request_user.id}, wallet_id={attrs.get('sender_wallet').id}, amount={attrs.get('amount')}, status=error"
            )
            raise serializers.ValidationError(
                "Insufficient balance in the sender wallet."
            )

    @override
    def validate(self, attrs):

        request_user = self.context["request"].user
        sender_user, receiver_user = self.__get_sender_and_receiver_user(attrs)

        if attrs.get("transaction_type") == Transaction.TransactionType.BANK_TXN:
            self.my_bank_txn_validator(attrs, request_user, sender_user, receiver_user)
        elif attrs.get("transaction_type") == Transaction.TransactionType.WALLET_TXN:
            self.my_wallet_txn_validator(
                attrs, request_user, sender_user, receiver_user
            )

        return attrs

    @override
    def create(self, validated_data):
        return create_transaction(
            sender_wallet=validated_data.get("sender_wallet"),
            receiver_wallet=validated_data.get("receiver_wallet"),
            amount=validated_data["amount"],
            remarks=validated_data.get("remarks"),
            bank_account=validated_data.get("bank_account"),
            transaction_type=validated_data.get("transaction_type"),
        )

    def update(self, instance, validated_data):
        if "remarks" in validated_data:
            instance.remarks = validated_data["remarks"]
            instance.save(update_fields=["remarks", "updated_at"])
            logger.info(
                f"action=update_transaction, transaction_id={instance.pk}, status=success"
            )
        return instance


class TransactionListSerializer(TransactionBankMetadataSerializer):
    class Meta:
        model = Transaction
        fields = (
            "txn_id",
            "sender_wallet",
            "receiver_wallet",
            "amount",
            "transaction_type",
            "bank_account_id",
            "bank_status",
            "remarks",
            "created_at",
        )
        read_only_fields = fields
