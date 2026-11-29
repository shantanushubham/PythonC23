from typing import override

from rest_framework import serializers

import bank_account
from bank_account.models import BankAccount

from .models import Transaction
from .services import create_transaction


class TransactionSerializer(serializers.ModelSerializer):

    bank_account = serializers.PrimaryKeyRelatedField(
        queryset=BankAccount.objects.all(),
        required=False,
        allow_null=True,
        default=None,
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
        )
        read_only_fields = ("txn_id", "created_at", "updated_at")

    def my_bank_txn_validator(self, attrs):
        if (
            attrs.get("sender_wallet") is not None
            and attrs.get("receiver_wallet") is not None
        ):
            raise serializers.ValidationError(
                "Sender and receiver wallet cannot be both provided for bank transaction."
            )

        if attrs.get("bank_account") is None:
            raise serializers.ValidationError(
                "Bank account is required for bank transaction."
            )

        logged_in_user = self.context["request"].user
        provided_bank_account: BankAccount | None = attrs.get("bank_account")
        if provided_bank_account is None:
            raise serializers.ValidationError(
                "Bank account is required for bank transaction."
            )
        if provided_bank_account.user != logged_in_user:
            raise serializers.ValidationError("You can only use your own bank account.")

    @override
    def validate(self, attrs):
        if attrs.get("transaction_type") == Transaction.TransactionType.BANK_TXN:
            self.my_bank_txn_validator(attrs)

        return attrs

    @override
    def create(self, validated_data):
        return create_transaction(
            sender_wallet=validated_data["sender_wallet"],
            receiver_wallet=validated_data["receiver_wallet"],
            amount=validated_data["amount"],
            remarks=validated_data.get("remarks"),
            bank_account=validated_data.get("bank_account"),
            transaction_type=validated_data.get("transaction_type"),
        )

    def update(self, instance, validated_data):
        if "remarks" in validated_data:
            instance.remarks = validated_data["remarks"]
            instance.save(update_fields=["remarks", "updated_at"])
        return instance


class TransactionListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = (
            "txn_id",
            "sender_wallet",
            "receiver_wallet",
            "amount",
            "remarks",
            "created_at",
        )
        read_only_fields = fields
