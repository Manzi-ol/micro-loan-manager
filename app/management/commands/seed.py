from decimal import Decimal

from django.core.management.base import BaseCommand

from app.models import Borrower, Loan, Repayment


class Command(BaseCommand):
    help = "Create demo borrowers and loans"

    def handle(self, *args, **options):
        if Borrower.objects.filter(national_id="DEMO-001").exists():
            self.stdout.write("Demo data already present.")
            return
        aline = Borrower.objects.create(name="Aline Uwase", national_id="DEMO-001", phone="0788000091", district="Gasabo")
        eric = Borrower.objects.create(name="Eric Niyonzima", national_id="DEMO-002", phone="0788000092", district="Huye")
        loan = Loan.objects.create(borrower=aline, principal=Decimal("500000"), annual_rate=Decimal("15"),
                                   term_months=12, start_date="2026-09-01")
        Loan.objects.create(borrower=eric, principal=Decimal("250000"), annual_rate=Decimal("12"),
                            term_months=6, start_date="2026-11-01")
        Repayment.objects.create(loan=loan, amount=Decimal("100000"), date="2026-11-01")
        self.stdout.write("Loan demo data created.")
