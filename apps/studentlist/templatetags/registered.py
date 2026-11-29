from django import template
from django.db import DatabaseError
from django.db.models import BooleanField, ExpressionWrapper, Q

from ..models import EventStudentList, RegisteredStudent

register = template.Library()


@register.inclusion_tag("studentlist/_registered_students.html", takes_context=True)
def registered_students(context, event):
    """The 'Registered students' table on the event page.

    Only the public columns are ever read from the database (values()), so a CNIC or a registration
    number can never reach the page. If the table is missing or anything goes wrong, the section is
    simply left out and the rest of the event page keeps working."""
    request = context.get("request")
    out = {"show": False, "login_needed": False, "students": [], "note": "", "next_url": ""}
    try:
        setting = EventStudentList.objects.filter(event=event).first()
        if not setting or setting.visibility == EventStudentList.HIDDEN:
            return out
        user = getattr(request, "user", None)
        logged_in = bool(user and user.is_authenticated)
        if setting.visibility == EventStudentList.MEMBERS and not logged_in:
            out["login_needed"] = True
            out["next_url"] = getattr(request, "path", "/")
            return out
        out["students"] = list(
            RegisteredStudent.objects.filter(event=event).order_by("id").values(
                "full_name", "roll_number", "semester", "institute", "department"
            ).annotate(
                has_cnic=ExpressionWrapper(~Q(cnic=""), output_field=BooleanField()),
                has_reg=ExpressionWrapper(~Q(registration_number=""), output_field=BooleanField()),
            )
        )
        out["note"] = setting.note
        out["show"] = True
    except DatabaseError:
        return {"show": False, "login_needed": False, "students": [], "note": "", "next_url": ""}
    return out
