from decimal import Decimal
from unittest.mock import call, patch

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from bank_account.models import BankAccount, BankTransaction
from transactions.models import Transaction

from .models import CashbackTransaction
from .services import draw_cashback


class CashbackDrawTests(SimpleTestCase):
    @patch("cashback.services.randbelow")
    def test_ineligible_amount_skips_the_draw(self, draw):
        self.assertIsNone(draw_cashback(Decimal("19.99")))
        draw.assert_not_called()

    @patch("cashback.services.randbelow", return_value=99)
    def test_losing_draw_does_not_pick_an_amount(self, draw):
        self.assertIsNone(draw_cashback(Decimal("20.00")))
        draw.assert_called_once_with(100)

    @patch("cashback.services.randbelow", side_effect=[0, 0])
    def test_minimum_transfer_can_win_one_rupee(self, draw):
        self.assertEqual(draw_cashback(Decimal("20.00")), Decimal("1.00"))
        self.assertEqual(draw.call_args_list, [call(100), call(1)])

    @patch("cashback.services.randbelow", side_effect=[0, 25, 0, 9900])
    def test_upper_bound_is_rounded_down_and_capped(self, draw):
        self.assertEqual(draw_cashback(Decimal("25.19")), Decimal("1.25"))
        self.assertEqual(draw_cashback(Decimal("5000.00")), Decimal("100.00"))
        self.assertEqual(draw.call_args_list, [call(100), call(26), call(100), call(9901)])


class CashbackApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.sender = user_model.objects.create_user(username="sender@example.com")
        cls.receiver = user_model.objects.create_user(username="receiver@example.com")
        cls.sender.wallet.balance = Decimal("100.00")
        cls.sender.wallet.save(update_fields=["balance"])

    def setUp(self):
        self.url = reverse("transaction-list")
        self.client.force_authenticate(self.sender)

    def transfer(self, **overrides):
        return self.client.post(
            self.url,
            {
                "sender_wallet": self.sender.wallet.pk,
                "receiver_wallet": self.receiver.wallet.pk,
                "amount": "20.00",
                **overrides,
            },
            format="json",
        )

    @patch("cashback.services.randbelow", return_value=0)
    def test_winner_gets_credit_and_linked_cashback_record(self, draw):
        response = self.transfer()
        self.assertEqual(response.status_code, 201, response.data)
        original = Transaction.objects.get(pk=response.data["txn_id"])
        self.assertEqual(original.transaction_type, Transaction.TransactionType.WALLET_TXN)

        cashback = CashbackTransaction.objects.get().transaction
        self.assertEqual(cashback.transaction_type, Transaction.TransactionType.CASHBACK_TXN)
        self.assertIsNone(cashback.sender_wallet_id)
        self.assertEqual(cashback.receiver_wallet_id, self.sender.wallet.pk)
        self.assertEqual(cashback.amount, Decimal("1.00"))
        self.assertEqual(Transaction.objects.count(), 2)
        self.assertEqual(draw.call_args_list, [call(100), call(1)])

        self.sender.wallet.refresh_from_db()
        self.receiver.wallet.refresh_from_db()
        self.assertEqual(self.sender.wallet.balance, Decimal("81.00"))
        self.assertEqual(self.receiver.wallet.balance, Decimal("20.00"))

        history = self.client.get(self.url).data["results"]
        self.assertEqual({row["transaction_type"] for row in history}, {"WALLET", "CASHBACK"})
        self.client.force_authenticate(self.receiver)
        self.assertEqual(self.client.get(self.url).data["count"], 1)

    @patch("cashback.services.randbelow", return_value=99)
    def test_losing_transfer_creates_no_cashback_rows(self, draw):
        self.assertEqual(self.transfer().status_code, 201)
        draw.assert_called_once_with(100)
        self.assertEqual(Transaction.objects.count(), 1)
        self.assertFalse(CashbackTransaction.objects.exists())

    @patch("cashback.services.randbelow")
    def test_failed_transfer_is_not_entered_in_the_draw(self, draw):
        response = self.transfer(amount="101.00")
        self.assertEqual(response.status_code, 400, response.data)
        draw.assert_not_called()
        self.assertFalse(Transaction.objects.exists())

    @patch("cashback.services.randbelow")
    def test_bank_transfer_is_not_eligible(self, draw):
        account = BankAccount.objects.create(
            user=self.sender,
            account_holder_name="Sender",
            bank_name="Test Bank",
            account_number="123456789012",
            ifsc_code="TEST0001234",
        )
        response = self.transfer(
            receiver_wallet=None, transaction_type="BANK", bank_account=account.pk
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(BankTransaction.objects.filter(pk=response.data["txn_id"]).exists())
        draw.assert_not_called()
        self.assertFalse(CashbackTransaction.objects.exists())

    @patch("cashback.services.randbelow")
    def test_cashback_cannot_be_requested_through_the_api(self, draw):
        response = self.transfer(sender_wallet=None, transaction_type="CASHBACK")
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("transaction_type", response.data)
        draw.assert_not_called()
        self.assertFalse(Transaction.objects.exists())

    @patch("cashback.services.randbelow", return_value=0)
    def test_cashback_write_failure_rolls_back_the_whole_transfer(self, _draw):
        with patch.object(
            CashbackTransaction.objects, "create", side_effect=RuntimeError("write failed")
        ):
            with self.assertRaisesMessage(RuntimeError, "write failed"):
                self.transfer()

        self.sender.wallet.refresh_from_db()
        self.receiver.wallet.refresh_from_db()
        self.assertEqual(self.sender.wallet.balance, Decimal("100.00"))
        self.assertEqual(self.receiver.wallet.balance, Decimal("0.00"))
        self.assertFalse(Transaction.objects.exists())
