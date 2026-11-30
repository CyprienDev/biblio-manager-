import unittest
from decimal import Decimal
from support import fixture
from biblio.return_service import ReturnService
from biblio.account_ledger import AccountLedger
from biblio.models.account import Account
from biblio.models.ledger_entry import LedgerEntry
from biblio.models.payment import Payment
from biblio.payment_service import PaymentService


class ContractTests(unittest.TestCase):
    def test_book_member_and_inventory_share_circulation_state(self):
        day, book, member, manager = fixture()
        loan = manager.create_loan(book, member, day)
        self.assertIs(loan.livre, book)
        self.assertEqual(member.emprunts_en_cours, 1)
        self.assertEqual(book.exemplaires_dispo, 0)
        self.assertEqual(manager.inventory.get(loan.copy_id).status, "loaned")
        self.assertTrue(ReturnService(manager).return_loan(loan.id, day))
        self.assertEqual(member.emprunts_en_cours, 0)
        self.assertEqual(book.exemplaires_dispo, 1)
        self.assertEqual(manager.inventory.get(loan.copy_id).status, "available")

    def test_payment_preserves_other_member_balance(self):
        day, _, member, _ = fixture()
        ledger = AccountLedger()
        ledger.register(Account(member.id))
        ledger.register(Account(2))
        ledger.post(LedgerEntry("a", member.id, Decimal("5.00"), day))
        ledger.post(LedgerEntry("b", 2, Decimal("7.00"), day))
        payment = Payment("p", member.id, Decimal("5.00"), day)
        service = PaymentService(ledger)
        self.assertTrue(service.pay(payment))
        self.assertFalse(service.pay(payment))
        self.assertEqual(ledger.balance(member.id), Decimal("0"))
        self.assertEqual(ledger.balance(2), Decimal("7.00"))
