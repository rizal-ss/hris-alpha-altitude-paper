from django import forms
from django.db.models import Q

from employee.models import Employee
from .models import Payslip


class PayslipForm(forms.ModelForm):
    class Meta:
        model = Payslip
        fields = ["employee", "year", "month", "file"]

        widgets = {
            "employee": forms.Select(
                attrs={
                    "class": "w-full rounded-lg border-gray-300"
                }
            ),
            "year": forms.NumberInput(
                attrs={
                    "class": "w-full rounded-lg border-gray-300",
                    "min": 2000,
                }
            ),
            "month": forms.Select(
                attrs={
                    "class": "w-full rounded-lg border-gray-300"
                }
            ),
            "file": forms.ClearableFileInput(
                attrs={
                    "class": "w-full rounded-lg border-gray-300"
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        employees = Employee.objects.select_related("user")

        if self.instance.pk:
            employees = employees.filter(
                Q(user__is_active=True) | Q(pk=self.instance.employee_id)
            )
        else:
            employees = employees.filter(user__is_active=True)

        self.fields["employee"].queryset = employees.order_by("name")

        self.fields["employee"].label = "Karyawan"
        self.fields["year"].label = "Tahun"
        self.fields["month"].label = "Bulan"
        self.fields["file"].label = "File Slip Gaji"

    def clean_file(self):
        file = self.cleaned_data.get("file")

        if not file:
            raise forms.ValidationError(
                "File slip gaji wajib diunggah."
            )

        allowed_extensions = [".pdf", ".jpg", ".png"]
        filename = file.name.lower()

        if not any(
            filename.endswith(ext)
            for ext in allowed_extensions
        ):
            raise forms.ValidationError(
                "File hanya boleh berupa PDF, JPG, atau PNG."
            )

        if file.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "Ukuran file maksimal 5 MB."
            )

        return file

    def clean(self):
        cleaned_data = super().clean()

        employee = cleaned_data.get("employee")
        if employee and not employee.user.is_active:
            if not self.instance.pk or employee.pk != self.instance.employee_id:
                self.add_error(
                    "employee",
                    "Slip gaji baru hanya dapat diberikan kepada karyawan aktif."
                )

        year = cleaned_data.get("year")
        month = cleaned_data.get("month")

        if employee and year and month:
            existing = Payslip.objects.filter(
                employee=employee,
                year=year,
                month=month,
            )

            if self.instance.pk:
                existing = existing.exclude(
                    pk=self.instance.pk
                )

            if existing.exists():
                raise forms.ValidationError(
                    "Slip gaji untuk karyawan, tahun, dan bulan tersebut sudah ada."
                )

        return cleaned_data