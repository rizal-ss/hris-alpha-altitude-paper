from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from datetime import date
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from employee.models import Employee, Contract, BPJS
from employee.models import PermissionRequest, LeaveRequest

from .forms import EmployeeCreateForm, EmployeeEditForm


User = get_user_model()


@login_required
@never_cache
def dashboard(request):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    return render(
        request,
        "dashboards/hrd.html",
    )


@login_required
@never_cache
def employee_list(request):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    employees = Employee.objects.select_related("user").order_by("name")

    search = request.GET.get("search", "").strip()

    if search:
        employees = employees.filter(
            name__icontains=search
        ) | employees.filter(
            nik__icontains=search
        ) | employees.filter(
            department__icontains=search
        )

    paginator = Paginator(employees, 5)
    page_number = request.GET.get("page")
    employees = paginator.get_page(page_number)

    return render(
        request,
        "hrd/employees/list.html",
        {
            "employees": employees,
            "search": search,
        },
    )


@login_required
@never_cache
def employee_create(request):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    if request.method == "POST":
        form = EmployeeCreateForm(request.POST)

        if form.is_valid():
            with transaction.atomic():

                # =========================
                # BUAT AKUN KARYAWAN
                # =========================
                username = form.cleaned_data["username"]
                password = form.cleaned_data["password"]

                user = User.objects.create_user(
                    username=username,
                    password=password,
                    role=User.Role.KARYAWAN,
                    is_active=True,
                )

                # =========================
                # SIMPAN DATA EMPLOYEE
                # =========================
                employee = form.save(commit=False)
                employee.user = user
                employee.save()

                # =========================
                # SIMPAN DATA KONTRAK
                # =========================
                Contract.objects.create(
                    employee=employee,
                    status=form.cleaned_data["contract_status"],
                    end_date=form.cleaned_data["contract_end_date"],
                )

                # =========================
                # SIMPAN DATA BPJS
                # =========================
                BPJS.objects.create(
                    employee=employee,
                    bpjs_tk=form.cleaned_data["bpjs_tk"],
                    bpjs_kes=form.cleaned_data["bpjs_kes"],
                )

            messages.success(
                request,
                "Karyawan berhasil ditambahkan dan akun login berhasil dibuat.",
            )

            return redirect("hrd:employee_list")

    else:
        form = EmployeeCreateForm()

    return render(
        request,
        "hrd/employees/form.html",
        {
            "form": form,
        },
    )


@login_required
@never_cache
def employee_detail(request, pk):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = get_object_or_404(
        Employee,
        pk=pk,
    )

    current_year = date.today().year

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

    return render(
        request,
        "hrd/employees/detail.html",
        {
            "employee": employee,
            "current_year": current_year,
            "total_leave_days": total_leave_days,
            "used_leave_days": used_leave_days,
            "remaining_leave_days": remaining_leave_days,
        },
    )


@login_required
@never_cache
def employee_edit(request, pk):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = get_object_or_404(
        Employee.objects.select_related("user"),
        pk=pk,
    )

    if request.method == "POST":
        form = EmployeeEditForm(
            request.POST,
            instance=employee,
        )

        if form.is_valid():
            with transaction.atomic():

                # =========================
                # SIMPAN DATA EMPLOYEE
                # =========================
                form.save()

                # =========================
                # SIMPAN DATA KONTRAK
                # =========================
                contract = employee.contracts.order_by("-id").first()

                if contract:
                    contract.status = form.cleaned_data["contract_status"]
                    contract.end_date = form.cleaned_data["contract_end_date"]
                    contract.save()

                else:
                    Contract.objects.create(
                        employee=employee,
                        status=form.cleaned_data["contract_status"],
                        end_date=form.cleaned_data["contract_end_date"],
                    )

                # =========================
                # SIMPAN DATA BPJS
                # =========================
                bpjs, created = BPJS.objects.get_or_create(
                    employee=employee,
                )

                bpjs.bpjs_tk = form.cleaned_data["bpjs_tk"]
                bpjs.bpjs_kes = form.cleaned_data["bpjs_kes"]
                bpjs.save()

            messages.success(
                request,
                "Data karyawan berhasil diperbarui.",
            )

            return redirect("hrd:employee_list")

    else:
        form = EmployeeEditForm(
            instance=employee,
        )

    return render(
        request,
        "hrd/employees/form.html",
        {
            "form": form,
            "employee": employee,
            "is_edit": True,
        },
    )


@login_required
@never_cache
def leave_requests(request):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    leaves = LeaveRequest.objects.select_related(
        "employee"
    ).order_by("-id")

    # =========================
    # SEARCH NAMA / NIK
    # =========================
    search = request.GET.get("search", "").strip()

    if search:
        leaves = leaves.filter(
            employee__name__icontains=search
        ) | leaves.filter(
            employee__nik__icontains=search
        )

    # =========================
    # PAGINATOR
    # =========================
    paginator = Paginator(leaves, 5)
    page_number = request.GET.get("page")
    leaves = paginator.get_page(page_number)

    # DETEKSI POTENSI BENTROK JADWAL CUTI
    for leave in leaves:
        leave.conflict_count = 0

        if leave.status == "PENDING":
            leave.conflict_count = LeaveRequest.objects.filter(
                status="APPROVED",
                employee__department=leave.employee.department,
                start_date__lte=leave.end_date,
                end_date__gte=leave.start_date,
            ).exclude(
                employee=leave.employee
            ).count()

    return render(
        request,
        "hrd/leave_requests.html",
        {
            "leaves": leaves,
            "search": search,
        },
    )


@login_required
@never_cache
def permission_requests(request):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    permissions = PermissionRequest.objects.select_related(
        "employee"
    ).order_by("-id")

    # =========================
    # SEARCH NAMA / NIK
    # =========================
    search = request.GET.get("search", "").strip()

    if search:
        permissions = permissions.filter(
            employee__name__icontains=search
        ) | permissions.filter(
            employee__nik__icontains=search
        )

    # =========================
    # PAGINATOR
    # =========================
    paginator = Paginator(permissions, 5)
    page_number = request.GET.get("page")
    permissions = paginator.get_page(page_number)

    return render(
        request,
        "hrd/permission_requests.html",
        {
            "permissions": permissions,
            "search": search,
        },
    )

@login_required
@never_cache
@require_POST
def employee_toggle_active(request, pk):
    if request.user.role != User.Role.HRD:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = get_object_or_404(
        Employee.objects.select_related("user"),
        pk=pk,
    )

    user = employee.user

    # Pastikan hanya akun KARYAWAN yang bisa diubah
    if user.role != User.Role.KARYAWAN:
        return render(
            request,
            "403.html",
            status=403,
        )

    user.is_active = not user.is_active
    user.save(update_fields=["is_active"])

    if user.is_active:
        messages.success(
            request,
            f"Akun karyawan {employee.name} berhasil diaktifkan kembali.",
        )
    else:
        messages.success(
            request,
            f"Akun karyawan {employee.name} berhasil dinonaktifkan.",
        )

    return redirect("hrd:employee_list")