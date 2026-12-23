from employee.models import Employee


def hitung_karyawan(role):
    if role not in ["HRD", "MANAGER"]:
        return {
            "error": "Anda tidak memiliki akses untuk melihat data karyawan."
        }

    total = Employee.objects.count()

    return {
        "total_karyawan": total
    }