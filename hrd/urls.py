from django.urls import path
from . import views

app_name = "hrd"

urlpatterns = [
    path("", views.employee_list, name="employee_list"),
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/create/", views.employee_create, name="employee_create"),
    path("employees/<int:pk>/", views.employee_detail, name="employee_detail"),
    path("employees/<int:pk>/edit/", views.employee_edit, name="employee_edit"),
    path("employees/<int:pk>/toggle-active/", views.employee_toggle_active, name="employee_toggle_active"),

    #cuti
    path( "leave-requests/", views.leave_requests, name="leave_requests", ),

    #izin
    path( "permission-requests/", views.permission_requests, name="permission_requests", ),
]