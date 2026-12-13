import logging

from rest_framework import serializers

from .models import BankAccount

logger = logging.getLogger(__name__)


class UpperCaseCharField(serializers.CharField):
    """Trims and upper-cases input *before* validators run."""

    # to_internal_value is called before any validators are run.
    # Valiidators are rules that are used to validate the data.
    def to_internal_value(self, data):
        return super().to_internal_value(data).upper()


class BankAccountSerializer(serializers.ModelSerializer):
    # Declaring the field explicitly drops the model's validators, so reuse them
    # here (the IFSC regex lives on BankAccount.ifsc_code). Input is upper-cased
    # first, so "hdfc0001234" is accepted but "BAD" is not.
    ifsc_code = UpperCaseCharField(
        max_length=11,
        validators=BankAccount._meta.get_field("ifsc_code").validators,
    )

    class Meta:
        model = BankAccount
        fields = (
            "id",
            "account_holder_name",
            "bank_name",
            "account_number",
            "ifsc_code",
            "account_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    # validate is called after all fields are validated on an individual level.
    # It is used to validate the data on a global level.
    def validate(self, attrs):

        # Situation 1: New Bank Account
            # self.instance is None
        # Situation 2: Updating Existing Bank Account
            # self.instance is not None

        # self.instance is the object that is already in the database and is used only during update scenario.

        # Get the request sent by the client from context.
        request = self.context["request"]

        # Get IFSC Code and Account Number from the request. If they are not present, get them from the instance.
        ifsc = attrs.get("ifsc_code", getattr(self.instance, "ifsc_code", None))
        number = attrs.get(
            "account_number", getattr(self.instance, "account_number", None)
        )
        # query = SELECT * FROM bank_account WHERE user_id = request.user.id AND ifsc_code = ifsc AND account_number = number
        qs = BankAccount.objects.filter(
            user=request.user, ifsc_code=ifsc, account_number=number
        )
        if self.instance:
            # If the instance is not None, we need to exclude the current instance from the queryset.]
            # query.append(AND id != instance.pk)
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            logger.error(
                f"action=save_bank_account, user_id={request.user.id}, ifsc_code={ifsc}, status=error"
            )
            raise serializers.ValidationError(
                "You have already added this bank account."
            )
        return attrs
