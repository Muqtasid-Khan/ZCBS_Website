from django.apps import AppConfig


class StudentListConfig(AppConfig):
    name = "apps.studentlist"
    label = "studentlist"
    verbose_name = "Registered students"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        # Built-in registrations flow into the 'Registered students' list automatically.
        from django.db.models.signals import post_delete, post_save

        from apps.registrations.models import Registration

        from . import builtin_sync
        post_save.connect(builtin_sync.on_registration_saved, sender=Registration, dispatch_uid="studentlist_reg_saved")
        post_delete.connect(builtin_sync.on_registration_deleted, sender=Registration, dispatch_uid="studentlist_reg_deleted")
