from django.apps import AppConfig


class StudentListConfig(AppConfig):
    name = "apps.studentlist"
    label = "studentlist"
    verbose_name = "Registered students"
    default_auto_field = "django.db.models.BigAutoField"
