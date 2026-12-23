from django.urls import path

from . import views


app_name = "finance"


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("payslips/", views.payslip_list, name="payslip_list"),
    path("payslips/upload/", views.payslip_create, name="payslip_create"),
    path("payslips/<int:pk>/edit/", views.payslip_edit, name="payslip_edit",),
    path("payslips/<int:pk>/delete/", views.payslip_delete, name="payslip_delete",),
]