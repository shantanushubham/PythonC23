import logging

from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import BankAccount
from .serializers import BankAccountSerializer

logger = logging.getLogger(__name__)


class BankAccountViewSet(viewsets.ModelViewSet):
    """Manage the caller's linked bank accounts."""

    queryset = BankAccount.objects.order_by("id")
    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

    def perform_create(self, serializer):
        account = serializer.save(user=self.request.user)
        logger.info(
            f"action=create_bank_account, user_id={self.request.user.id}, bank_account_id={account.id}, status=success"
        )

    def perform_update(self, serializer):
        account = serializer.save()
        logger.info(
            f"action=update_bank_account, user_id={self.request.user.id}, bank_account_id={account.id}, status=success"
        )

    def destroy(self, request, *args, **kwargs):
        account = self.get_object()
        try:
            response = super().destroy(request, *args, **kwargs)
        except ProtectedError:
            logger.error(
                f"action=delete_bank_account, user_id={request.user.id}, bank_account_id={account.id}, status=error"
            )
            return Response(
                {"detail": "This bank account has transaction history and cannot be removed."},
                status=status.HTTP_409_CONFLICT,
            )
        logger.info(
            f"action=delete_bank_account, user_id={request.user.id}, bank_account_id={account.id}, status=success"
        )
        return response
