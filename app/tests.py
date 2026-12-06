from datetime import date
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Borrower, Loan, Repayment
from .services import monthly_payment, outstanding, schedule


class LoanTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.borrower = Borrower.objects.create(name="Aline Uwase", national_id="1199870012345678", district="Gasabo")
        cls.loan = Loan.objects.create(borrower=cls.borrower, principal=Decimal("100000"),
                                       annual_rate=Decimal("12"), term_months=12, start_date="2026-09-01")

    def test_monthly_payment_amortised(self):
        self.assertAlmostEqual(monthly_payment(self.loan), 8884.88, places=2)

    def test_zero_interest(self):
        loan = Loan(principal=Decimal("120000"), annual_rate=Decimal("0"), term_months=12, start_date="2026-01-01")
        self.assertAlmostEqual(monthly_payment(loan), 10000.0, places=2)

    def test_schedule_length_and_dates(self):
        rows = schedule(self.loan)
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0]["n"], 1)
        self.assertLess(rows[0]["due"], rows[-1]["due"])

    def test_pages_render(self):
        for url in ["/", "/borrowers/", "/loans/", "/loans/%s/" % self.loan.pk, "/loans/new/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_create_loan(self):
        r = self.client.post("/loans/new/", {"borrower": self.borrower.pk, "principal": "200000",
                                             "annual_rate": "10", "term_months": "6",
                                             "start_date": "2026-12-01"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Loan.objects.count(), 2)

    def test_repayment_reduces_outstanding(self):
        before = outstanding(self.loan)
        self.client.post("/loans/%s/repay/" % self.loan.pk, {"amount": "50000"})
        self.assertAlmostEqual(float(before - outstanding(self.loan)), 50000.0, places=2)

    def test_overpayment_rejected(self):
        self.client.post("/loans/%s/repay/" % self.loan.pk, {"amount": "9999999"})
        self.assertEqual(Repayment.objects.count(), 0)

    def test_full_repayment_marks_loan_repaid(self):
        total = outstanding(self.loan)
        self.client.post("/loans/%s/repay/" % self.loan.pk, {"amount": str(total)})
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.status, "repaid")

    def test_seed_is_idempotent(self):
        out = StringIO()
        call_command("seed", stdout=out)
        count = Borrower.objects.count()
        call_command("seed", stdout=out)
        self.assertEqual(Borrower.objects.count(), count)
        self.assertGreaterEqual(count, 2)
