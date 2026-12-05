from django.db import models


class CashbackTransaction(models.Model):
    transaction = models.OneToOneField(
        "transactions.Transaction",
        on_delete=models.PROTECT,
        primary_key=True,
        related_name="cashback_transaction",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "cashbak_txn_table"
