from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from .models import Borrower, Loan, Repayment
from .services import monthly_payment, outstanding, schedule


def opts(items, selected=None):
    return [{"value": str(i.pk), "label": str(i), "selected": str(i.pk) == str(selected or "")} for i in items]


def form_page(request, title, fields, save, cancel):
    if request.method == "POST":
        data = {f["name"]: request.POST.get(f["name"], "").strip() for f in fields}
        try:
            return redirect(save(data))
        except (ValidationError, ValueError, IntegrityError) as exc:
            if hasattr(exc, "messages"):
                message = exc.messages[0]
            elif "UNIQUE constraint failed" in str(exc):
                message = "That record already exists."
            else:
                message = str(exc) or "Please check the form."
            messages.error(request, message)
            for field in fields:
                if field["name"] in data:
                    field["value"] = data[field["name"]]
    return render(request, "form.html", {"title": title, "fields": fields, "cancel": cancel})


def table(request, title, columns, rows, add_url=None, subtitle=""):
    return render(request, "list.html", {"title": title, "columns": columns, "rows": rows,
                                         "add_url": add_url, "subtitle": subtitle})


def home(request):
    loans = Loan.objects.select_related("borrower")
    active = [l for l in loans if l.status == "active"]
    total_out = sum((outstanding(l) for l in active), 0.0)
    return render(request, "index.html", {
        "borrowers": Borrower.objects.count(), "loans": loans.count(), "active": len(active),
        "outstanding": total_out, "today": date.today(),
        "recent": loans[:6],
    })


def borrowers(request):
    rows = [{"cells": [b.name, b.national_id, b.district or "-", b.loans.count()],
             "actions": [{"label": "Loans", "url": "/loans/?borrower=%s" % b.pk}]}
            for b in Borrower.objects.order_by("name")]
    return table(request, "Borrowers", ["Name", "National ID", "District", "Loans"], rows, "/borrowers/new/",
                 "Everyone who has borrowed from the fund.")


def borrower_new(request):
    fields = [
        {"name": "name", "label": "Full name", "required": True},
        {"name": "national_id", "label": "National ID", "required": True},
        {"name": "phone", "label": "Phone"},
        {"name": "district", "label": "District"},
    ]

    def save(data):
        borrower = Borrower(**data)
        borrower.full_clean()
        borrower.save()
        return "/borrowers/"
    return form_page(request, "New borrower", fields, save, "/borrowers/")


def loans(request):
    qs = Loan.objects.select_related("borrower")
    borrower = request.GET.get("borrower")
    if borrower:
        qs = qs.filter(borrower_id=borrower)
    rows = [{"cells": [l.borrower.name, l.principal, "%s%%" % l.annual_rate, l.term_months,
                       l.status, outstanding(l)],
             "actions": [{"label": "Open", "url": "/loans/%s/" % l.pk}]} for l in qs]
    return table(request, "Loans", ["Borrower", "Principal", "Rate", "Months", "Status", "Outstanding"],
                 rows, "/loans/new/", "Amortised loans and their remaining balance.")


def loan_new(request):
    fields = [
        {"name": "borrower", "label": "Borrower", "type": "select", "options": opts(Borrower.objects.order_by("name"))},
        {"name": "principal", "label": "Principal", "type": "number", "step": "0.01", "required": True},
        {"name": "annual_rate", "label": "Annual rate (%)", "type": "number", "step": "0.01", "value": "15", "required": True},
        {"name": "term_months", "label": "Term (months)", "type": "number", "value": "12", "required": True},
        {"name": "start_date", "label": "Start date", "type": "date", "value": date.today().isoformat(), "required": True},
    ]

    def save(data):
        loan = Loan(borrower_id=data["borrower"] or None, principal=Decimal(data["principal"]),
                    annual_rate=Decimal(data["annual_rate"]), term_months=int(data["term_months"]),
                    start_date=data["start_date"], status="active")
        loan.full_clean()
        loan.save()
        return "/loans/%s/" % loan.pk
    return form_page(request, "New loan", fields, save, "/loans/")


def loan_detail(request, pk):
    loan = get_object_or_404(Loan.objects.select_related("borrower"), pk=pk)
    return render(request, "detail.html", {
        "loan": loan, "schedule": schedule(loan), "payment": monthly_payment(loan),
        "outstanding": outstanding(loan), "repayments": loan.repayments.order_by("-date"),
    })


def repay(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    try:
        amount = Decimal(request.POST.get("amount", "0"))
    except ValueError:
        amount = Decimal("0")
    if amount <= 0:
        messages.error(request, "Repayment must be greater than zero.")
    elif float(amount) > outstanding(loan) + 0.01:
        messages.error(request, "Repayment is larger than the outstanding balance.")
    else:
        Repayment.objects.create(loan=loan, amount=amount, date=date.today())
        if outstanding(loan) <= 0:
            loan.status = "repaid"
            loan.save(update_fields=["status"])
        messages.success(request, "Repayment recorded.")
    return redirect("/loans/%s/" % loan.pk)
