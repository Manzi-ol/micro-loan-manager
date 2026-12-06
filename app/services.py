from calendar import monthrange
from datetime import date


def add_months(day, months):
    if not isinstance(day, date):
        day = date.fromisoformat(str(day)[:10])
    month = day.month - 1 + months
    year = day.year + month // 12
    month = month % 12 + 1
    last = monthrange(year, month)[1]
    return date(year, month, min(day.day, last))


def monthly_payment(loan):
    principal = float(loan.principal)
    rate = float(loan.annual_rate) / 100.0 / 12.0
    months = int(loan.term_months)
    if months <= 0:
        return 0.0
    if rate == 0:
        return round(principal / months, 2)
    return round(principal * rate / (1 - (1 + rate) ** (-months)), 2)


def schedule(loan):
    principal = float(loan.principal)
    rate = float(loan.annual_rate) / 100.0 / 12.0
    months = int(loan.term_months)
    payment = monthly_payment(loan)
    balance = principal
    rows = []
    for n in range(1, months + 1):
        interest = round(balance * rate, 2)
        due_principal = payment - interest
        if n == months or due_principal > balance:
            due_principal = balance
        due_payment = round(due_principal + interest, 2)
        rows.append({
            "n": n,
            "due": add_months(loan.start_date, n).isoformat(),
            "payment": "%.2f" % due_payment,
            "interest": "%.2f" % interest,
            "principal": "%.2f" % due_principal,
        })
        balance = round(balance - due_principal, 2)
    return rows


def outstanding(loan):
    total = monthly_payment(loan) * int(loan.term_months)
    paid = sum(float(item.amount) for item in loan.repayments.all())
    return max(0.0, round(total - paid, 2))
