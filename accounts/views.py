from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache

from .forms import LoginForm
from .models import User

@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return redirect_by_role(user)
    else:
        form = LoginForm()

    return render(request, "accounts/login.html", {"form": form})


@login_required
@never_cache
def logout_view(request):
    logout(request)
    return redirect("accounts:login")


def redirect_by_role(user):
    if user.role == User.Role.KARYAWAN:
        return redirect("employee:dashboard")

    if user.role == User.Role.MANAGER:
        return redirect("manager:dashboard")

    if user.role == User.Role.FINANCE:
        return redirect("finance:dashboard")

    if user.role == User.Role.HRD:
        return redirect("hrd:employee_list")

    return redirect("accounts:login")