import logging

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

User = get_user_model()

logger = logging.getLogger(__name__)


class SignupSerializer(serializers.ModelSerializer):
    # The email is stored as the model's username.
    email = serializers.EmailField(source="username")
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    confirm_password = serializers.CharField(
        write_only=True, style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "password",
            "confirm_password",
        )
        read_only_fields = ("id",)

    def validate_email(self, value):
        if User.objects.filter(username__iexact=value).exists():
            logger.error(f"action=signup, email={value}, status=error")
            raise serializers.ValidationError("A user with this email already exists.")
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("confirm_password"):
            logger.error(f"action=signup, email={attrs['username']}, status=error")
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )
        candidate = User(
            username=attrs["username"],
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", ""),
        )
        try:
            validate_password(attrs["password"], user=candidate)
        except ValidationError:
            logger.error(f"action=signup, email={attrs['username']}, status=error")
            raise
        return attrs

    def create(self, validated_data):
        # Default Django manager; User.save() syncs email with username.
        # User.save() also creates the user's wallet, atomically.
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            username=attrs["email"].lower(),
            password=attrs["password"],
        )
        if user is None:
            logger.error(
                f"action=login, email={attrs['email'].lower()}, status=error"
            )
            raise serializers.ValidationError(
                "Invalid email or password.", code="authorization"
            )
        attrs["user"] = user
        return attrs


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            logger.error(f"action=change_password, user_id={user.id}, status=error")
            raise serializers.ValidationError("Old password is incorrect.")
        return value

    def validate_new_password(self, value):
        user = self.context["request"].user
        try:
            validate_password(value, user=user)
        except ValidationError:
            logger.error(f"action=change_password, user_id={user.id}, status=error")
            raise
        return value
