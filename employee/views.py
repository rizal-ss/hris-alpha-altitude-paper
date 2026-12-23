from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, render, redirect
from datetime import date
from django.views.decorators.cache import never_cache

from .models import Employee, PermissionRequest, LeaveRequest
from .forms import ChangePasswordForm, PermissionRequestForm, LeaveRequestForm
from finance.models import Payslip
from django.core.paginator import Paginator


User = get_user_model()


@login_required
@never_cache
def profile(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    return render(
        request,
        "employee/profile.html",
        {
            "employee": employee,
        },
    )


@login_required
@never_cache
def dashboard(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    current_year = date.today().year

    # =========================
    # SISA CUTI
    # =========================
    approved_leaves = employee.leave_requests.filter(
        status=LeaveRequest.Status.APPROVED,
        start_date__year=current_year,
    )

    used_leave_days = sum(
        leave.total_days
        for leave in approved_leaves
    )

    total_leave_days = 12

    remaining_leave_days = max(
        total_leave_days - used_leave_days,
        0,
    )

    # =========================
    # PENGAJUAN MENUNGGU
    # =========================
    pending_leaves = employee.leave_requests.filter(
        status=LeaveRequest.Status.PENDING
    ).count()

    pending_permissions = employee.permission_requests.filter(
        status=PermissionRequest.Status.PENDING
    ).count()

    # =========================
    # AKTIVITAS TERBARU
    # =========================
    latest_leaves = employee.leave_requests.all()[:5]

    latest_permissions = employee.permission_requests.all()[:5]

    latest_requests = []

    for leave in latest_leaves:
        latest_requests.append({
            "type": "Cuti",
            "start_date": leave.start_date,
            "end_date": leave.end_date,
            "status": leave.status,
        })

    for permission in latest_permissions:
        latest_requests.append({
            "type": "Izin",
            "start_date": permission.start_date,
            "end_date": permission.end_date,
            "status": permission.status,
        })

    latest_requests = sorted(
        latest_requests,
        key=lambda item: item["start_date"],
        reverse=True,
    )[:5]

    return render(
        request,
        "employee/dashboard.html",
        {
            "employee": employee,
            "remaining_leave_days": remaining_leave_days,
            "pending_leaves": pending_leaves,
            "pending_permissions": pending_permissions,
            "latest_requests": latest_requests,
        },
    )


@login_required
@never_cache
def change_password(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    if request.method == "POST":
        form = ChangePasswordForm(
            request.user,
            request.POST,
        )

        if form.is_valid():
            request.user.set_password(
                form.cleaned_data["new_password"]
            )

            request.user.save()

            messages.success(
                request,
                "Password berhasil diubah. Silakan login kembali dengan password baru.",
            )

            return redirect("accounts:login")

    else:
        form = ChangePasswordForm(request.user)

    return render(
        request,
        "employee/change_password.html",
        {
            "form": form,
        },
    )

@login_required
@never_cache
def permission_create(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    if request.method == "POST":
        form = PermissionRequestForm(request.POST, request.FILES)

        if form.is_valid():
            permission = form.save(commit=False)

            permission.employee = employee
            permission.save()

            messages.success(
                request,
                "Pengajuan izin berhasil dikirim.",
            )

            return redirect("employee:permission_history")

    else:
        form = PermissionRequestForm()

    return render(
        request,
        "employee/permission_form.html",
        {
            "form": form,
        },
    )


@login_required
@never_cache
def permission_history(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    permissions = employee.permission_requests.all()

    paginator = Paginator(permissions, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "employee/permission_history.html",
        {
            "permissions": page_obj,
            "page_obj": page_obj,
        },
    )

@login_required
@never_cache
def permission_edit(request, pk):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    permission = get_object_or_404(
        PermissionRequest,
        pk=pk,
        employee=employee,
    )

    # Hanya pengajuan PENDING yang boleh diedit
    if permission.status != PermissionRequest.Status.PENDING:
        return render(
            request,
            "403.html",
            status=403,
        )

    if request.method == "POST":
        form = PermissionRequestForm(
            request.POST,
            request.FILES,
            instance=permission,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Pengajuan izin berhasil diperbarui.",
            )

            return redirect("employee:permission_history")

    else:
        form = PermissionRequestForm(
            instance=permission,
        )

    return render(
        request,
        "employee/permission_form.html",
        {
            "form": form,
            "editing": True,
        },
    )

@login_required
@never_cache
def leave_create(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    current_year = date.today().year

    # =========================
    # SISA CUTI
    # =========================
    approved_leaves = employee.leave_requests.filter(
        status=LeaveRequest.Status.APPROVED,
        start_date__year=current_year,
    )

    used_leave_days = sum(
        leave.total_days
        for leave in approved_leaves
    )

    total_leave_days = 12

    remaining_leave_days = max(
        total_leave_days - used_leave_days,
        0,
    )

    if request.method == "POST":

        form = LeaveRequestForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():

            start_date = form.cleaned_data["start_date"]
            end_date = form.cleaned_data["end_date"]

            requested_days = (
                end_date - start_date
            ).days + 1

            # =========================
            # VALIDASI SISA CUTI
            # =========================

            if remaining_leave_days <= 0:

                form.add_error(
                    None,
                    "Sisa cuti Anda sudah habis.",
                )

            elif requested_days > remaining_leave_days:

                form.add_error(
                    None,
                    f"Pengajuan cuti {requested_days} hari "
                    f"melebihi sisa cuti {remaining_leave_days} hari.",
                )

            else:

                leave = form.save(commit=False)
                leave.employee = employee
                leave.save()

                messages.success(
                    request,
                    "Pengajuan cuti berhasil dikirim.",
                )

                return redirect(
                    "employee:leave_history"
                )

    else:

        form = LeaveRequestForm()

    return render(
        request,
        "employee/leave_form.html",
        {
            "form": form,
            "remaining_leave_days": remaining_leave_days,
            "total_leave_days": total_leave_days,
            "current_year": current_year,
        },
    )


@login_required
@never_cache
def leave_history(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    leaves = employee.leave_requests.all()

    paginator = Paginator(leaves, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "employee/leave_history.html",
        {
            "leaves": page_obj,
            "page_obj": page_obj,
        },
    )

@login_required
@never_cache
def leave_edit(request, pk):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    leave = get_object_or_404(
        LeaveRequest,
        pk=pk,
        employee=employee,
    )

    # Hanya pengajuan PENDING yang boleh diedit
    if leave.status != LeaveRequest.Status.PENDING:
        return render(
            request,
            "403.html",
            status=403,
        )

    current_year = date.today().year

    # =========================
    # SISA CUTI
    # =========================
    approved_leaves = employee.leave_requests.filter(
        status=LeaveRequest.Status.APPROVED,
        start_date__year=current_year,
    )

    used_leave_days = sum(
        item.total_days
        for item in approved_leaves
    )

    total_leave_days = 12

    remaining_leave_days = max(
        total_leave_days - used_leave_days,
        0,
    )

    if request.method == "POST":

        form = LeaveRequestForm(
            request.POST,
            request.FILES,
            instance=leave,
        )

        if form.is_valid():

            start_date = form.cleaned_data["start_date"]
            end_date = form.cleaned_data["end_date"]

            requested_days = (
                end_date - start_date
            ).days + 1

            # =========================
            # VALIDASI SISA CUTI
            # =========================

            if remaining_leave_days <= 0:

                form.add_error(
                    None,
                    "Sisa cuti Anda sudah habis.",
                )

            elif requested_days > remaining_leave_days:

                form.add_error(
                    None,
                    f"Pengajuan cuti {requested_days} hari "
                    f"melebihi sisa cuti {remaining_leave_days} hari.",
                )

            else:

                form.save()

                messages.success(
                    request,
                    "Pengajuan cuti berhasil diperbarui.",
                )

                return redirect(
                    "employee:leave_history"
                )

    else:

        form = LeaveRequestForm(
            instance=leave,
        )

    return render(
        request,
        "employee/leave_form.html",
        {
            "form": form,
            "editing": True,
            "remaining_leave_days": remaining_leave_days,
            "total_leave_days": total_leave_days,
            "current_year": current_year,
        },
    )


@login_required
@never_cache
def payslip_list(request):
    if request.user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = request.user.employee_profile

    payslips = employee.payslips.all()

    year = request.GET.get("year")
    month = request.GET.get("month")

    if year:
        payslips = payslips.filter(year=year)

    if month:
        payslips = payslips.filter(month=month)

    years = employee.payslips.values_list(
        "year",
        flat=True,
    ).distinct().order_by("-year")

    paginator = Paginator(payslips, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "employee/payslip_list.html",
        {
            "payslips": page_obj,
            "page_obj": page_obj,
            "years": years,
            "selected_year": year,
            "selected_month": month,
            "month_choices": Payslip.MONTH_CHOICES,
        },
    )