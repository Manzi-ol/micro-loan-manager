from django.contrib import admin

from .models import Borrower, Loan, Repayment

admin.site.register([Borrower, Loan, Repayment])
