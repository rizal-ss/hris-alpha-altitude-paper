from django.urls import path

from . import views


app_name = "manager"


urlpatterns = [
    # DASHBOARD
    path("", views.dashboard, name="dashboard"),

    # DATA KARYAWAN
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/<int:pk>/", views.employee_detail, name="employee_detail"),

    # CUTI KARYAWAN
    path("leave-requests/", views.leave_requests, name="leave_requests"),
    path("leave-requests/<int:pk>/approve/", views.leave_approve, name="leave_approve"),
    path("leave-requests/<int:pk>/reject/", views.leave_reject, name="leave_reject"),

    # IZIN KARYAWAN
    path("permission-requests/", views.permission_requests, name="permission_requests"),
    path("permission-requests/<int:pk>/approve/", views.permission_approve, name="permission_approve"),
    path("permission-requests/<int:pk>/reject/", views.permission_reject, name="permission_reject"),
]