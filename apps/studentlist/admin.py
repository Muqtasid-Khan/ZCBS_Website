from django.contrib import admin

from apps.events.admin import EventAdmin

from .models import EventStudentList, RegisteredStudent


class StudentListSettingInline(admin.StackedInline):
    model = EventStudentList
    max_num = 1
    extra = 1
    can_delete = False
    fields = ["visibility", "note"]
    verbose_name = "Registered students setting"
    verbose_name_plural = "Registered students - who can see the list on the event page"


class RegisteredStudentInline(admin.TabularInline):
    model = RegisteredStudent
    extra = 3
    fields = ["full_name", "roll_number", "semester", "institute", "department", "cnic", "registration_number"]
    verbose_name = "Registered student"
    verbose_name_plural = "Registered students (type in the Google Form responses)"


# Show both blocks on every Event page in the admin.
EventAdmin.inlines = [*EventAdmin.inlines, StudentListSettingInline, RegisteredStudentInline]


@admin.register(RegisteredStudent)
class RegisteredStudentAdmin(admin.ModelAdmin):
    list_display = ["full_name", "event", "roll_number", "semester", "institute", "department", "cnic", "registration_number"]
    list_filter = ["event", "institute", "department"]
    search_fields = ["full_name", "roll_number", "institute", "department", "registration_number", "cnic"]
    list_select_related = ["event"]
    list_per_page = 100
