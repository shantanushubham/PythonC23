import uuid
from unittest.mock import patch

from django.test import SimpleTestCase

from tasks import (
    generate_daily_snapshot,
    reconcile_pending_transactions,
    send_transaction_notification,
)


class TaskTests(SimpleTestCase):
    @patch("tasks.time.sleep")
    def test_notification_waits_then_returns_the_message(self, sleep):
        transaction_id = uuid.uuid4()
        result = send_transaction_notification.run(
            transaction_id, "alice@example.com", "You have a debit of amount 25.00 from your wallet."
        )
        sleep.assert_called_once_with(5)
        self.assertEqual(
            result,
            "You have a debit of amount 25.00 from your wallet."
            f" || Transaction {transaction_id} notification sent to alice@example.com",
        )

    def test_reconcile_pending_transactions(self):
        self.assertEqual(
            reconcile_pending_transactions.run(),
            "Reconciling pending transactions",
        )

    def test_generate_daily_snapshot(self):
        self.assertEqual(generate_daily_snapshot.run(), "Generating daily snapshot")
