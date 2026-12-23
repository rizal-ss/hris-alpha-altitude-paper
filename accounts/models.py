from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        KARYAWAN = "KARYAWAN", "Karyawan"
        MANAGER = "MANAGER", "Manager"
        FINANCE = "FINANCE", "Finance"
        HRD = "HRD", "HRD"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.KARYAWAN,
    )

    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"