
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Employee(models.Model):
    MARITAL_STATUS_CHOICES = [
        ("KAWIN", "Kawin"),
        ("TIDAK_KAWIN", "Tidak Kawin"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="employee_profile",
    )

    name = models.CharField(
        max_length=150,
        verbose_name="Nama Karyawan",
    )

    nik = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="NIK",
    )

    department = models.CharField(
        max_length=100,
        verbose_name="Departemen",
    )

    position = models.CharField(
        max_length=100,
        verbose_name="Jabatan",
    )

    join_date = models.DateField(
        verbose_name="Tanggal Masuk",
    )

    marital_status = models.CharField(
        max_length=20,
        choices=MARITAL_STATUS_CHOICES,
        verbose_name="Status Pernikahan",
    )

    number_of_children = models.PositiveIntegerField(default=0)

    @property
    def ptkp_status(self):
        if self.marital_status == "KAWIN":
            return f"K{self.number_of_children}"

        return f"TK{self.number_of_children}"

    def __str__(self):
        return f"{self.name} - {self.nik}"


class Contract(models.Model):
    CONTRACT_STATUS_CHOICES = [
        ("KONTRAK", "Kontrak"),
        ("TIDAK_KONTRAK", "Belum Kontrak"),
    ]

    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="contracts",
    )

    status = models.CharField(
        max_length=20,
        choices=CONTRACT_STATUS_CHOICES,
        default="TIDAK_KONTRAK",
        verbose_name="Status Kontrak",
    )

    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Masa Berakhir Kontrak",
    )

    def clean(self):
        super().clean()

        if self.status == "KONTRAK" and not self.end_date:
            raise ValidationError({
                "end_date": "Masa berakhir kontrak wajib diisi jika status Kontrak."
            })

        if self.status == "TIDAK_KONTRAK" and self.end_date:
            raise ValidationError({
                "end_date": "Masa berakhir kontrak harus kosong jika belum kontrak."
            })

    def __str__(self):
        return f"{self.employee.name} - {self.get_status_display()}"


class BPJS(models.Model):
    BPJS_STATUS_CHOICES = [
        ("ADA", "Ada"),
        ("TIDAK_ADA", "Tidak Ada"),
    ]

    employee = models.OneToOneField(
        Employee,
        on_delete=models.PROTECT,
        related_name="bpjs",
    )

    bpjs_tk = models.CharField(
        max_length=10,
        choices=BPJS_STATUS_CHOICES,
        default="TIDAK_ADA",
        verbose_name="BPJS Ketenagakerjaan",
    )

    bpjs_kes = models.CharField(
        max_length=10,
        choices=BPJS_STATUS_CHOICES,
        default="TIDAK_ADA",
        verbose_name="BPJS Kesehatan",
    )

    def __str__(self):
        return f"BPJS - {self.employee.name}"


class PermissionRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Menunggu Persetujuan"
        APPROVED = "APPROVED", "Disetujui"
        REJECTED = "REJECTED", "Ditolak"

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="permission_requests",
    )

    start_date = models.DateField(verbose_name="Tanggal Mulai")
    end_date = models.DateField(verbose_name="Tanggal Selesai")
    reason = models.TextField(verbose_name="Alasan")

    rejection_reason = models.TextField(
        blank=True,
        null=True,
        verbose_name="Alasan Penolakan",
    )

    attachment = models.FileField(
        upload_to="permissions/",
        blank=True,
        null=True,
        verbose_name="Lampiran",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Pengajuan Izin"
        verbose_name_plural = "Pengajuan Izin"

    def __str__(self):
        return f"{self.employee.name} - {self.start_date} s/d {self.end_date}"


class LeaveRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Menunggu Persetujuan"
        APPROVED = "APPROVED", "Disetujui"
        REJECTED = "REJECTED", "Ditolak"

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="leave_requests",
    )

    start_date = models.DateField(verbose_name="Tanggal Mulai")
    end_date = models.DateField(verbose_name="Tanggal Selesai")
    reason = models.TextField(verbose_name="Alasan")

    rejection_reason = models.TextField(
        blank=True,
        null=True,
        verbose_name="Alasan Penolakan",
    )

    attachment = models.FileField(
        upload_to="leaves/",
        blank=True,
        null=True,
        verbose_name="Lampiran",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Pengajuan Cuti"
        verbose_name_plural = "Pengajuan Cuti"

    @property
    def total_days(self):
        return (self.end_date - self.start_date).days + 1

    def __str__(self):
        return f"{self.employee.name} - {self.start_date} s/d {self.end_date}"
