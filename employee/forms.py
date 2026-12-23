from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from employee.models import Employee, PermissionRequest
from .models import LeaveRequest

User = get_user_model()


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(
        label="Password Lama",
        widget=forms.PasswordInput,
    )

    new_password = forms.CharField(
        label="Password Baru",
        widget=forms.PasswordInput,
        validators=[validate_password],
    )

    new_password_confirm = forms.CharField(
        label="Konfirmasi Password Baru",
        widget=forms.PasswordInput,
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_old_password(self):
        old_password = self.cleaned_data["old_password"]

        if not self.user.check_password(old_password):
            raise forms.ValidationError(
                "Password lama tidak sesuai."
            )

        return old_password

    def clean(self):
        cleaned_data = super().clean()

        new_password = cleaned_data.get("new_password")
        new_password_confirm = cleaned_data.get("new_password_confirm")

        if new_password and new_password_confirm:
            if new_password != new_password_confirm:
                raise forms.ValidationError(
                    "Password baru dan konfirmasi password tidak sama."
                )

        return cleaned_data

class PermissionRequestForm(forms.ModelForm):

    class Meta:
        model = PermissionRequest
        fields = [
            "start_date",
            "end_date",
            "reason",
            "attachment",
        ]

        widgets = {
            "start_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "end_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "reason": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Masukkan alasan izin...",
                }
            ),
        }

    def clean_end_date(self):
        start_date = self.cleaned_data.get("start_date")
        end_date = self.cleaned_data.get("end_date")

        if start_date and end_date and end_date < start_date:
            raise forms.ValidationError(
                "Tanggal selesai tidak boleh sebelum tanggal mulai."
            )

        return end_date

    def clean_attachment(self):
        attachment = self.cleaned_data.get("attachment")

        if not attachment:
            return attachment

        allowed_extensions = [
            ".pdf",
            ".jpg",
            ".png",
        ]

        extension = attachment.name.lower()

        if not any(extension.endswith(ext) for ext in allowed_extensions):
            raise forms.ValidationError(
                "Lampiran hanya boleh berupa PDF, JPG, atau PNG."
            )

        if attachment.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "Ukuran lampiran maksimal 5 MB."
            )

        return attachment

class LeaveRequestForm(forms.ModelForm):

    class Meta:
        model = LeaveRequest
        fields = [
            "start_date",
            "end_date",
            "reason",
            "attachment",
        ]

        widgets = {
            "start_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "end_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "reason": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Masukkan alasan cuti...",
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date:

            # Tanggal selesai tidak boleh sebelum tanggal mulai
            if end_date < start_date:
                raise forms.ValidationError(
                    "Tanggal selesai tidak boleh sebelum tanggal mulai."
                )

            # Cuti harus berada pada tahun yang sama
            if start_date.year != end_date.year:
                raise forms.ValidationError(
                    "Pengajuan cuti tidak boleh melewati tahun."
                )

        return cleaned_data

    def clean_start_date(self):
        start_date = self.cleaned_data.get("start_date")

        if start_date:
            from datetime import date

            if start_date < date.today():
                raise forms.ValidationError(
                    "Tanggal mulai cuti tidak boleh sebelum hari ini."
                )

        return start_date

    def clean_attachment(self):
        attachment = self.cleaned_data.get("attachment")

        if attachment:
            allowed_extensions = [
                ".pdf",
                ".jpg",
                ".png",
            ]

            extension = attachment.name.lower()

            if not any(extension.endswith(ext) for ext in allowed_extensions):
                raise forms.ValidationError(
                    "Format file harus PDF, JPG, atau PNG."
                )

            if attachment.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Ukuran file maksimal 5 MB."
                )

        return attachment