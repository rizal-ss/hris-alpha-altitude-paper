from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from datetime import date
from django.views.decorators.cache import never_cache

from accounts.models import User
import employee
from employee.models import Employee, LeaveRequest, PermissionRequest


@login_required
@never_cache
def dashboard(request):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    total_employees = Employee.objects.count()

    pending_leaves = LeaveRequest.objects.filter(
        status=LeaveRequest.Status.PENDING
    ).count()

    pending_permissions = PermissionRequest.objects.filter(
        status=PermissionRequest.Status.PENDING
    ).count()

    total_requests = (
        LeaveRequest.objects.count()
        + PermissionRequest.objects.count()
    )

    latest_leaves = LeaveRequest.objects.select_related(
        "employee"
    ).order_by("-id")[:5]

    latest_permissions = PermissionRequest.objects.select_related(
        "employee"
    ).order_by("-id")[:5]

    latest_requests = []

    for leave in latest_leaves:
        latest_requests.append({
            "employee": leave.employee,
            "type": "Cuti",
            "start_date": leave.start_date,
            "end_date": leave.end_date,
            "status": leave.status,
        })

    for permission in latest_permissions:
        latest_requests.append({
            "employee": permission.employee,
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
        "manager/dashboard.html",
        {
            "total_employees": total_employees,
            "pending_leaves": pending_leaves,
            "pending_permissions": pending_permissions,
            "total_requests": total_requests,
            "latest_requests": latest_requests,
        },
    )

@login_required
@never_cache
def employee_list(request):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    employees = Employee.objects.select_related(
        "user"
    ).order_by("name")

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
        "manager/employees/list.html",
        {
            "employees": employees,
            "search": search,
        },
    )


@login_required
@never_cache
def employee_detail(request, pk):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    employee = get_object_or_404(
        Employee.objects.select_related(
            "user",
            "bpjs",
        ).prefetch_related(
            "contracts",
            "leave_requests",
        ),
        pk=pk,
    )

    # =========================
    # SISA CUTI
    # =========================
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

    # Ambil kontrak terbaru
    contract = employee.contracts.order_by("-id").first()

    return render(
        request,
        "manager/employees/detail.html",
        {
            "employee": employee,
            "contract": contract,
            "remaining_leave_days": remaining_leave_days,
            "used_leave_days": used_leave_days,
            "total_leave_days": total_leave_days,
            "current_year": current_year,
        },
    )


@login_required
@never_cache
def leave_requests(request):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    leaves = LeaveRequest.objects.select_related(
        "employee"
    ).order_by("-id")

    search = request.GET.get("search", "").strip()

    if search:
        leaves = leaves.filter(
            employee__name__icontains=search
        ) | leaves.filter(
            employee__nik__icontains=search
        )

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
        "manager/leave_requests.html",
        {
            "leaves": leaves,
            "search": search,
        },
    )


@login_required
@never_cache
@require_POST
def leave_approve(request, pk):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    leave = get_object_or_404(
        LeaveRequest,
        pk=pk,
    )

    if leave.status != LeaveRequest.Status.PENDING:
        messages.error(
            request,
            "Pengajuan cuti sudah diproses.",
        )
        return redirect("manager:leave_requests")

    leave.status = LeaveRequest.Status.APPROVED
    leave.save()

    messages.success(
        request,
        "Pengajuan cuti berhasil disetujui.",
    )

    return redirect("manager:leave_requests")


@login_required
@never_cache
@require_POST
def leave_reject(request, pk):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    leave = get_object_or_404(
        LeaveRequest,
        pk=pk,
    )

    if leave.status != LeaveRequest.Status.PENDING:
        messages.error(
            request,
            "Pengajuan cuti sudah diproses.",
        )
        return redirect("manager:leave_requests")

    rejection_reason = request.POST.get(
        "rejection_reason",
        ""
    ).strip()

    if not rejection_reason:
        messages.error(
            request,
            "Alasan penolakan wajib diisi.",
        )
        return redirect("manager:leave_requests")

    leave.status = LeaveRequest.Status.REJECTED
    leave.rejection_reason = rejection_reason
    leave.save()

    messages.success(
        request,
        "Pengajuan cuti berhasil ditolak.",
    )

    return redirect("manager:leave_requests")

@login_required
@never_cache
def permission_requests(request):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    permissions = PermissionRequest.objects.select_related(
        "employee"
    ).order_by("-id")

    search = request.GET.get("search", "").strip()

    if search:
        permissions = permissions.filter(
            employee__name__icontains=search
        ) | permissions.filter(
            employee__nik__icontains=search
        )

    paginator = Paginator(permissions, 5)

    page_number = request.GET.get("page")

    permissions = paginator.get_page(page_number)

    return render(
        request,
        "manager/permission_requests.html",
        {
            "permissions": permissions,
            "search": search,
        },
    )


@login_required
@never_cache
@require_POST
def permission_approve(request, pk):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    permission = get_object_or_404(
        PermissionRequest,
        pk=pk,
    )

    if permission.status != PermissionRequest.Status.PENDING:
        messages.error(
            request,
            "Pengajuan izin sudah diproses.",
        )
        return redirect("manager:permission_requests")

    permission.status = PermissionRequest.Status.APPROVED
    permission.save()

    messages.success(
        request,
        "Pengajuan izin berhasil disetujui.",
    )

    return redirect("manager:permission_requests")


@login_required
@never_cache
@require_POST
def permission_reject(request, pk):
    if request.user.role != User.Role.MANAGER:
        return render(
            request,
            "403.html",
            status=403,
        )

    permission = get_object_or_404(
        PermissionRequest,
        pk=pk,
    )

    if permission.status != PermissionRequest.Status.PENDING:
        messages.error(
            request,
            "Pengajuan izin sudah diproses.",
        )
        return redirect("manager:permission_requests")

    rejection_reason = request.POST.get(
        "rejection_reason",
        ""
    ).strip()

    if not rejection_reason:
        messages.error(
            request,
            "Alasan penolakan wajib diisi.",
        )
        return redirect("manager:permission_requests")

    permission.status = PermissionRequest.Status.REJECTED
    permission.rejection_reason = rejection_reason
    permission.save()

    messages.success(
        request,
        "Pengajuan izin berhasil ditolak.",
    )

    return redirect("manager:permission_requests")