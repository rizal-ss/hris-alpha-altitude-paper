from django import forms
from django.contrib.auth import get_user_model

from employee.models import Employee, Contract, BPJS


User = get_user_model()


class EmployeeCreateForm(forms.ModelForm):
    # =========================
    # AKUN LOGIN
    # =========================
    username = forms.CharField(
        label="Username",
        max_length=150,
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        min_length=8,
    )

    password_confirm = forms.CharField(
        label="Konfirmasi Password",
        widget=forms.PasswordInput,
        min_length=8,
    )

    # =========================
    # KONTRAK
    # =========================
    contract_status = forms.ChoiceField(
        label="Status Kontrak",
        choices=Contract.CONTRACT_STATUS_CHOICES,
    )

    contract_end_date = forms.DateField(
        label="Masa Berakhir Kontrak",
        required=False,
        widget=forms.DateInput(
            attrs={"type": "date"}
        ),
    )

    # =========================
    # BPJS
    # =========================
    bpjs_tk = forms.ChoiceField(
        label="BPJS Ketenagakerjaan",
        choices=BPJS.BPJS_STATUS_CHOICES,
    )

    bpjs_kes = forms.ChoiceField(
        label="BPJS Kesehatan",
        choices=BPJS.BPJS_STATUS_CHOICES,
    )

    class Meta:
        model = Employee

        fields = [
            "name",
            "nik",
            "department",
            "position",
            "join_date",
            "marital_status",
            "number_of_children",
        ]

        widgets = {
            "join_date": forms.DateInput(
                attrs={"type": "date"}
            ),
        }

        labels = {
            "name": "Nama Karyawan",
            "nik": "NIK",
            "department": "Departemen",
            "position": "Jabatan",
            "join_date": "Tanggal Masuk",
            "marital_status": "Status Pernikahan",
            "number_of_children": "Jumlah Anak",
        }

    # =========================
    # VALIDASI USERNAME
    # =========================
    def clean_username(self):
        username = self.cleaned_data["username"]

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "Username sudah digunakan."
            )

        return username

    # =========================
    # VALIDASI NIK
    # =========================
    def clean_nik(self):
        nik = self.cleaned_data["nik"]

        if Employee.objects.filter(nik=nik).exists():
            raise forms.ValidationError(
                "NIK sudah terdaftar."
            )

        return nik

    # =========================
    # VALIDASI JUMLAH ANAK
    # =========================
    def clean_number_of_children(self):
        number = self.cleaned_data["number_of_children"]

        if number < 0:
            raise forms.ValidationError(
                "Jumlah anak tidak boleh kurang dari 0."
            )

        return number

    # =========================
    # VALIDASI FORM
    # =========================
    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm:
            if password != password_confirm:
                self.add_error(
                    "password_confirm",
                    "Password dan konfirmasi password tidak sama."
                )

        contract_status = cleaned_data.get("contract_status")
        contract_end_date = cleaned_data.get("contract_end_date")

        if contract_status == "KONTRAK" and not contract_end_date:
            self.add_error(
                "contract_end_date",
                "Masa berakhir kontrak wajib diisi."
            )

        elif contract_status == "TIDAK_KONTRAK" and contract_end_date:
            self.add_error(
                "contract_end_date",
                "Masa berakhir kontrak harus kosong jika belum kontrak."
            )

        return cleaned_data


class EmployeeEditForm(forms.ModelForm):
    # =========================
    # KONTRAK
    # =========================
    contract_status = forms.ChoiceField(
        label="Status Kontrak",
        choices=Contract.CONTRACT_STATUS_CHOICES,
    )

    contract_end_date = forms.DateField(
        label="Masa Berakhir Kontrak",
        required=False,
        widget=forms.DateInput(
            attrs={"type": "date"}
        ),
    )

    # =========================
    # BPJS
    # =========================
    bpjs_tk = forms.ChoiceField(
        label="BPJS Ketenagakerjaan",
        choices=BPJS.BPJS_STATUS_CHOICES,
    )

    bpjs_kes = forms.ChoiceField(
        label="BPJS Kesehatan",
        choices=BPJS.BPJS_STATUS_CHOICES,
    )

    class Meta:
        model = Employee

        fields = [
            "name",
            "nik",
            "department",
            "position",
            "join_date",
            "marital_status",
            "number_of_children",
        ]

        widgets = {
            "join_date": forms.DateInput(
                attrs={"type": "date"}
            ),
        }

        labels = {
            "name": "Nama Karyawan",
            "nik": "NIK",
            "department": "Departemen",
            "position": "Jabatan",
            "join_date": "Tanggal Masuk",
            "marital_status": "Status Pernikahan",
            "number_of_children": "Jumlah Anak",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        employee = self.instance

        contract = employee.contracts.order_by("-id").first()

        if contract:
            self.fields["contract_status"].initial = contract.status
            self.fields["contract_end_date"].initial = contract.end_date

        if employee.pk:
            try:
                bpjs = employee.bpjs
                self.fields["bpjs_tk"].initial = bpjs.bpjs_tk
                self.fields["bpjs_kes"].initial = bpjs.bpjs_kes
            except BPJS.DoesNotExist:
                pass

    # =========================
    # VALIDASI NIK
    # =========================
    def clean_nik(self):
        nik = self.cleaned_data["nik"]

        if Employee.objects.filter(
            nik=nik
        ).exclude(
            pk=self.instance.pk
        ).exists():
            raise forms.ValidationError(
                "NIK sudah terdaftar."
            )

        return nik

    # =========================
    # VALIDASI KONTRAK
    # =========================
    def clean(self):
        cleaned_data = super().clean()

        contract_status = cleaned_data.get("contract_status")
        contract_end_date = cleaned_data.get("contract_end_date")

        if contract_status == "KONTRAK" and not contract_end_date:
            self.add_error(
                "contract_end_date",
                "Masa berakhir kontrak wajib diisi."
            )

        elif contract_status == "TIDAK_KONTRAK" and contract_end_date:
            self.add_error(
                "contract_end_date",
                "Masa berakhir kontrak harus kosong jika belum kontrak."
            )

        return cleaned_data