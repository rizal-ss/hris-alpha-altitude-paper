from django.urls import path

from . import views


app_name = "employee"


urlpatterns = [
    path("", views.profile, name="profile"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path( "change-password/", views.change_password, name="change_password", ),
    path( "permissions/", views.permission_history, name="permission_history", ),
    path( "permissions/create/", views.permission_create, name="permission_create", ),
    path( "permissions/<int:pk>/edit/", views.permission_edit, name="permission_edit", ),
    path( "leaves/", views.leave_create, name="leave_create", ),
    path( "leaves/history/", views.leave_history, name="leave_history", ),
    path( "leaves/<int:pk>/edit/", views.leave_edit, name="leave_edit", ),
    path("payslips/", views.payslip_list, name="payslip_list"),
]