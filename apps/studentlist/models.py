import re

from django.core.exceptions import ValidationError
from django.db import models


class EventStudentList(models.Model):
    """Per-event switch: who may see the 'Registered students' table on the public event page."""
    HIDDEN, MEMBERS, EVERYONE = "hidden", "members", "everyone"
    VISIBILITY = [
        (HIDDEN, "Hidden (only staff see it in the admin)"),
        (MEMBERS, "Logged-in members only"),
        (EVERYONE, "Everyone"),
    ]
    event = models.OneToOneField("events.Event", on_delete=models.CASCADE, related_name="student_list_setting")
    visibility = models.CharField("Show the list on the event page to", max_length=10, choices=VISIBILITY, default=HIDDEN)
    note = models.CharField("Short note above the list (optional)", max_length=250, blank=True)

    class Meta:
        verbose_name = "Registered students setting"
        verbose_name_plural = "Registered students setting"

    def __str__(self):
        return f"{self.event} - {self.get_visibility_display()}"


class RegisteredStudent(models.Model):
    """One person who registered through the Google Form. Entered by hand in the admin.

    The CNIC and registration number are shown in the admin only. The public page never receives them."""
    event = models.ForeignKey("events.Event", on_delete=models.CASCADE, related_name="registered_students")
    full_name = models.CharField("Name", max_length=150)
    roll_number = models.CharField("Roll number", max_length=40, blank=True)
    semester = models.CharField(max_length=20, blank=True)
    institute = models.CharField(max_length=150, blank=True)
    department = models.CharField("Department (BZU students)", max_length=120, blank=True)
    cnic = models.CharField("CNIC", max_length=15, blank=True, help_text="13 digits, e.g. 36302-1234567-1. Hidden on the website.")
    registration_number = models.CharField("Registration number", max_length=40, blank=True, help_text="Hidden on the website.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "Registered student"
        verbose_name_plural = "Registered students"

    def __str__(self):
        return f"{self.full_name} ({self.event})"

    def clean(self):
        super().clean()
        raw = (self.cnic or "").strip()
        if raw:
            digits = re.sub(r"\D", "", raw)
            if len(digits) != 13:
                raise ValidationError({"cnic": "A CNIC has 13 digits (for example 36302-1234567-1)."})
            self.cnic = f"{digits[:5]}-{digits[5:12]}-{digits[12]}"
        else:
            self.cnic = ""
