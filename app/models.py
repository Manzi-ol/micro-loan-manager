from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models


class Borrower(models.Model):
    name = models.CharField(max_length=80)
    national_id = models.CharField(max_length=30, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    district = models.CharField(max_length=60, blank=True)

    def __str__(self):
        return self.name


class Loan(models.Model):
    STATUS = [("active", "Active"), ("repaid", "Repaid")]
    borrower = models.ForeignKey(Borrower, on_delete=models.CASCADE, related_name="loans")
    principal = models.DecimalField(max_digits=12, decimal_places=2)
    annual_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("15.00"))
    term_months = models.PositiveIntegerField(default=12)
    start_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS, default="active")

    class Meta:
        ordering = ["-start_date", "-id"]

    def clean(self):
        if self.principal is not None and self.principal <= 0:
            raise ValidationError("Principal must be greater than zero.")
        if self.term_months is not None and self.term_months <= 0:
            raise ValidationError("Term must be at least one month.")
        if self.annual_rate is not None and self.annual_rate < 0:
            raise ValidationError("Interest rate cannot be negative.")

    def __str__(self):
        return "%s - %s" % (self.borrower, self.principal)


class Repayment(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name="repayments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()

    def clean(self):
        if self.amount is not None and self.amount <= 0:
            raise ValidationError("Repayment must be greater than zero.")

    def __str__(self):
        return "%s - %s" % (self.loan_id, self.amount)
