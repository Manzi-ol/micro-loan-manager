# Micro Loan Manager

> Project #87 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A microfinance back office: borrowers, amortised loans, monthly schedules, repayments and portfolio totals.

## Features

- Borrower registry with national ID
- Loan terms: principal, annual rate, term in months
- Standard amortised monthly payment calculation
- Month-by-month repayment schedule
- Record repayments and track outstanding balance
- Portfolio dashboard with active loans and total outstanding

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py seed
python manage.py runserver
```

Open http://127.0.0.1:8000. The SQLite file is created next to `manage.py`.

## Test

```bash
python manage.py test
```

## Layout

| File | Purpose |
|------|---------|
| `app/models.py` | Data model |
| `app/views.py` | Pages and workflows |
| `app/tests.py` | Tests |
| `app/management/commands/seed.py` | Demo data |

## How it works

`services.monthly_payment()` uses the standard amortisation formula `P*r / (1 - (1+r)^-n)` with a monthly rate, and `services.schedule()` builds one row per month. Outstanding is total scheduled payments minus recorded repayments, so a partial repayment is reflected immediately.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 5: Flagship & Portfolio-Level.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/micro-loan-manager)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t micro-loan-manager .
docker run -p 8000:8000 -e PORT=8000 micro-loan-manager
```
