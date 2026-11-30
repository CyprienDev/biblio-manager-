import unittest
from datetime import timedelta
from decimal import Decimal

from support import fixture
from biblio.models.account import Account
from biblio.models.ledger_entry import LedgerEntry
from biblio.account_ledger import AccountLedger
from biblio.reports import ReportGenerator
from biblio.return_service import ReturnService


class Tests(unittest.TestCase):
    def test_reports_and_no_mutation(self):
        day, book, member, manager = fixture()
        loan = manager.create_loan(book, member, day)
        ledger = AccountLedger()
        ledger.register(Account(member.id))
        ledger.post(LedgerEntry("f", member.id, Decimal("3"), day))
        report = ReportGenerator(list(manager.loans.values()), ledger)
        self.assertEqual(report.active_count(), 1)
        self.assertEqual(report.most_popular_books(), [(book.id, 1)])
        self.assertEqual(report.overdue_report(loan.date_retour_prevue + timedelta(days=1)), [loan])
        self.assertEqual(report.total_debt(), Decimal("3"))
        self.assertEqual(report.balances(), {member.id: Decimal("3")})
        self.assertEqual(len(ledger.entries), 1)
        ReturnService(manager).return_loan(loan.id, day)
        self.assertEqual(report.active_count(), 0)
        self.assertEqual(report.overdue_report(loan.date_retour_prevue + timedelta(days=1)), [])

    def test_financial_totals_preserve_cents_and_ignore_credit(self):
        from datetime import date
        from biblio.financial_report import balances, total_debt
        ledger = AccountLedger()
        for account_id, amount in ((1, "0.10"), (2, "0.20"), (3, "-1.00")):
            ledger.register(Account(account_id))
            ledger.post(LedgerEntry(str(account_id), account_id, Decimal(amount), date(2026, 10, 12)))
        self.assertEqual(total_debt(ledger), Decimal("0.30"))
        self.assertEqual(balances(ledger), {1: Decimal("0.10"), 2: Decimal("0.20"), 3: Decimal("-1.00")})
        self.assertEqual(len(ledger.entries), 3)
        self.assertEqual(total_debt(AccountLedger()), Decimal("0"))

    def test_popularity_ties_limits_and_returned_loans(self):
        from types import SimpleNamespace
        from biblio.circulation_report import most_popular_books
        def loan(book_id, returned=False):
            return SimpleNamespace(livre=SimpleNamespace(id=book_id),
                                   date_retour_reelle=True if returned else None)
        loans = [loan(3), loan(2, True), loan(1), loan(2)]
        original = list(loans)
        self.assertEqual(most_popular_books(iter(loans)), [(2, 2), (1, 1), (3, 1)])
        self.assertEqual(most_popular_books(loans, 1), [(2, 2)])
        self.assertEqual(most_popular_books(loans, 0), [])
        self.assertEqual(most_popular_books([]), [])
        with self.assertRaises(ValueError):
            most_popular_books(loans, -1)
        self.assertEqual(loans, original)

    def test_report_balances_are_independent_snapshots(self):
        from biblio.reports import ReportGenerator
        from biblio.account_ledger import AccountLedger
        from biblio.models.account import Account
        ledger = AccountLedger()
        ledger.register(Account(1))
        report = ReportGenerator([], ledger)
        snapshot = report.balances()
        snapshot[1] = Decimal("99.00")
        self.assertEqual(report.balances(), {1: Decimal("0")})
        self.assertEqual(report.total_debt(), Decimal("0"))
        self.assertEqual(ledger.entries, {})
