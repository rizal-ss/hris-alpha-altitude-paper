from django.db import models

from employee.models import Employee


class Payslip(models.Model):

    MONTH_CHOICES = [
        (1, "Januari"),
        (2, "Februari"),
        (3, "Maret"),
        (4, "April"),
        (5, "Mei"),
        (6, "Juni"),
        (7, "Juli"),
        (8, "Agustus"),
        (9, "September"),
        (10, "Oktober"),
        (11, "November"),
        (12, "Desember"),
    ]

    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="payslips",
        verbose_name="Karyawan",
    )

    year = models.PositiveIntegerField(
        verbose_name="Tahun",
    )

    month = models.PositiveSmallIntegerField(
        choices=MONTH_CHOICES,
        verbose_name="Bulan",
    )

    file = models.FileField(
        upload_to="payslips/",
        verbose_name="File Slip Gaji",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-year", "-month", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "year", "month"],
                name="unique_payslip_employee_year_month",
            )
        ]
        verbose_name = "Slip Gaji"
        verbose_name_plural = "Slip Gaji"

    def __str__(self):
        return (
            f"{self.employee.name} - "
            f"{self.get_month_display()} {self.year}"
        )