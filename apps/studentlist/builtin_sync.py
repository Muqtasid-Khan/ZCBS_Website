"""Keeps the 'Registered students' list in step with the website's built-in registration form.

A built-in registration appears in the list when it is fully confirmed (the participant sees the status
'Registered': any CASPAM check is finished and the payment is approved, or the event is free).
It is removed again if the registration is cancelled, refunded, rejected or deleted.

The registration number shown (hidden) in the list is the registration's reference.
CNIC stays empty: the built-in form does not collect it.
A problem in this module can never stop someone from registering."""
import logging

from django.db import transaction

logger = logging.getLogger(__name__)

# Shown for participants whose CASPAM student record was verified. Change here if needed.
CASPAM_INSTITUTE = "Bahauddin Zakariya University, Multan"
CASPAM_DEPARTMENT = "CASPAM"


def _answer(reg, *keys):
    """A value from the registration's extra form fields, matched by field key (case does not matter)."""
    answers = reg.answers if isinstance(reg.answers, dict) else {}
    wanted = {k.lower() for k in keys}
    for key, item in answers.items():
        if str(key).lower() in wanted and isinstance(item, dict):
            value = str(item.get("value", "")).strip()
            if value:
                return value
    return ""


def sync_registration(reg):
    """Adds, updates or removes the list entry of one built-in registration."""
    from .models import RegisteredStudent

    entries = RegisteredStudent.objects.filter(event_id=reg.event_id, registration_number=reg.reference)
    if reg.pass_blockers():            # cancelled, or CASPAM check pending, or payment not approved
        entries.delete()
        return "removed"

    institute = _answer(reg, "institute", "university", "institution")
    department = _answer(reg, "department")
    if reg.category == reg.CAT_CASPAM:
        institute = institute or CASPAM_INSTITUTE
        department = department or CASPAM_DEPARTMENT
    new = {
        "full_name": reg.full_name.strip()[:150],
        "roll_number": (reg.caspam_roll or _answer(reg, "roll_number", "roll"))[:40],
        "semester": _answer(reg, "semester")[:20],
        "institute": institute[:150],
        "department": department[:120],
    }
    entry = entries.order_by("id").first()
    if entry is None:
        RegisteredStudent.objects.create(event_id=reg.event_id, registration_number=reg.reference, **new)
        return "added"
    entry.full_name = new["full_name"]                      # always follows the registration
    for field in ("roll_number", "semester", "institute", "department"):
        if not getattr(entry, field):                       # never overwrite what staff typed by hand
            setattr(entry, field, new[field])
    entry.save()
    return "updated"


def _sync_by_pk(pk):
    from apps.registrations.models import Registration
    try:
        reg = Registration.objects.filter(pk=pk).first()
        if reg is not None:
            sync_registration(reg)
    except Exception:                                      # never break registration because of the list
        logger.warning("Registered students list could not be updated for registration %s", pk, exc_info=True)


def on_registration_saved(sender, instance, **kwargs):
    if kwargs.get("raw"):
        return
    pk = instance.pk
    transaction.on_commit(lambda: _sync_by_pk(pk))         # runs after the registration is safely saved


def on_registration_deleted(sender, instance, **kwargs):
    event_id, reference = instance.event_id, instance.reference

    def remove():
        try:
            from .models import RegisteredStudent
            RegisteredStudent.objects.filter(event_id=event_id, registration_number=reference).delete()
        except Exception:
            logger.warning("Registered students list could not be cleaned for a deleted registration", exc_info=True)
    transaction.on_commit(remove)
