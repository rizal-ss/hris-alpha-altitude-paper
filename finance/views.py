from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache

from accounts.models import User

from .forms import PayslipForm
from .models import Payslip


@login_required
@never_cache
def dashboard(request):
    if request.user.role != User.Role.FINANCE:
        return render(
            request,
            "403.html",
            status=403,
        )

    total_payslips = Payslip.objects.count()

    latest_payslips = Payslip.objects.select_related(
        "employee"
    ).order_by(
        "-created_at"
    )[:5]

    return render(
        request,
        "finance/dashboard.html",
        {
            "total_payslips": total_payslips,
            "latest_payslips": latest_payslips,
        },
    )


@login_required
@never_cache
def payslip_list(request):
    if request.user.role != User.Role.FINANCE:
        return render(
            request,
            "403.html",
            status=403,
        )

    payslips = Payslip.objects.select_related(
        "employee"
    ).all()

    year = request.GET.get("year")
    month = request.GET.get("month")
    search = request.GET.get("search")

    if year:
        payslips = payslips.filter(year=year)

    if month:
        payslips = payslips.filter(month=month)

    if search:
        payslips = payslips.filter(
            employee__name__icontains=search
        )

    paginator = Paginator(payslips, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    years = Payslip.objects.values_list(
        "year",
        flat=True,
    ).distinct().order_by("-year")

    return render(
        request,
        "finance/payslip_list.html",
        {
            "page_obj": page_obj,
            "years": years,
            "selected_year": year,
            "selected_month": month,
            "search": search or "",
            "month_choices": Payslip.MONTH_CHOICES,
        },
    )


@login_required
@never_cache
def payslip_create(request):
    if request.user.role != User.Role.FINANCE:
        return render(
            request,
            "403.html",
            status=403,
        )

    if request.method == "POST":
        form = PayslipForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Slip gaji berhasil diunggah.",
            )

            return redirect("finance:payslip_list")

    else:
        form = PayslipForm()

    return render(
        request,
        "finance/payslip_form.html",
        {
            "form": form,
        },
    )

@login_required
@never_cache
def payslip_edit(request, pk):
    if request.user.role != User.Role.FINANCE:
        return render(
            request,
            "403.html",
            status=403,
        )

    payslip = get_object_or_404(
        Payslip,
        pk=pk,
    )

    if request.method == "POST":
        form = PayslipForm(
            request.POST,
            request.FILES,
            instance=payslip,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Slip gaji berhasil diperbarui.",
            )

            return redirect("finance:payslip_list")

    else:
        form = PayslipForm(
            instance=payslip,
        )

    return render(
        request,
        "finance/payslip_form.html",
        {
            "form": form,
            "payslip": payslip,
            "is_edit": True,
        },
    )

@login_required
@never_cache
def payslip_delete(request, pk):
    if request.user.role != User.Role.FINANCE:
        return render(
            request,
            "403.html",
            status=403,
        )

    payslip = get_object_or_404(
        Payslip,
        pk=pk,
    )

    if request.method == "POST":
        payslip.file.delete(save=False)
        payslip.delete()

        messages.success(
            request,
            "Slip gaji berhasil dihapus.",
        )

        return redirect("finance:payslip_list")

    return render(
        request,
        "finance/payslip_list.html",
        {
            "payslip": payslip,
        },
    )