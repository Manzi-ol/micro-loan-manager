from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("borrowers/", views.borrowers, name="borrowers"),
    path("borrowers/new/", views.borrower_new, name="borrower_new"),
    path("loans/", views.loans, name="loans"),
    path("loans/new/", views.loan_new, name="loan_new"),
    path("loans/<int:pk>/", views.loan_detail, name="loan_detail"),
    path("loans/<int:pk>/repay/", views.repay, name="repay"),
]
