"""Receives 'Verified' registrations from the Google Sheet and keeps the website's
'Registered students' list in step with it.

Security: nothing happens unless the request carries the secret from the SHEET_SYNC_SECRET
environment variable. Without that variable the address is switched off completely."""
import hmac
import json
import os
import re

from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.events.models import Event

from .models import RegisteredStudent

MAX_BODY_BYTES = 300_000
MAX_ROWS = 100


def _clean(value, limit):
    return re.sub(r"\s+", " ", str(value if value is not None else "")).strip()[:limit]


def _cnic(value):
    digits = re.sub(r"\D", "", str(value if value is not None else ""))
    if not digits:
        return "", None
    if len(digits) != 13:
        return "", "CNIC does not have 13 digits, so it was left blank"
    return f"{digits[:5]}-{digits[5:12]}-{digits[12]}", None


@csrf_exempt
@require_POST
def sheet_sync(request):
    secret = os.environ.get("SHEET_SYNC_SECRET", "")
    if len(secret) < 20:
        return JsonResponse({"ok": False, "error": "Sync is not switched on yet."}, status=503)
    given = request.headers.get("X-Sync-Secret", "")
    if not hmac.compare_digest(given.encode("utf-8"), secret.encode("utf-8")):
        return JsonResponse({"ok": False, "error": "Not allowed."}, status=403)
    if len(request.body) > MAX_BODY_BYTES:
        return JsonResponse({"ok": False, "error": "Request too large."}, status=413)
    try:
        data = json.loads(request.body.decode("utf-8"))
        assert isinstance(data, dict)
    except (ValueError, AssertionError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Invalid request."}, status=400)

    event = Event.objects.filter(slug=_clean(data.get("event"), 220)).first()
    if event is None:
        return JsonResponse({"ok": False, "error": "No event with that web address (slug)."}, status=404)

    action = data.get("action", "sync")
    if action == "ping":
        return JsonResponse({"ok": True, "event": event.title,
                             "students": RegisteredStudent.objects.filter(event=event).count()})
    if action != "sync":
        return JsonResponse({"ok": False, "error": "Unknown action."}, status=400)

    rows = data.get("rows")
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        return JsonResponse({"ok": False, "error": f"Send between 0 and {MAX_ROWS} rows."}, status=400)

    out = {"ok": True, "added": 0, "updated": 0, "removed": 0, "warnings": []}
    with transaction.atomic():
        for item in rows:
            if not isinstance(item, dict):
                continue
            label = f"Row {_clean(item.get('row'), 10) or '?'}"
            rid = _clean(item.get("registration_id"), 40)
            if not rid:
                out["warnings"].append(f"{label}: no Registration ID, skipped")
                continue
            existing = RegisteredStudent.objects.filter(event=event, registration_number=rid)
            if _clean(item.get("status"), 30).lower() != "verified":
                removed, _ = existing.delete()
                out["removed"] += removed
                continue
            name = _clean(item.get("full_name"), 150)
            if not name:
                out["warnings"].append(f"{label}: no name, skipped")
                continue
            cnic, problem = _cnic(item.get("cnic"))
            if problem:
                out["warnings"].append(f"{label}: {problem}")
            fields = {
                "full_name": name,
                "roll_number": _clean(item.get("roll_number"), 40),
                "semester": _clean(item.get("semester"), 20),
                "institute": _clean(item.get("institute"), 150),
                "cnic": cnic,
            }
            student = existing.order_by("id").first()
            if student:
                for key, value in fields.items():
                    setattr(student, key, value)
                student.save()
                out["updated"] += 1
            else:
                RegisteredStudent.objects.create(event=event, registration_number=rid, **fields)
                out["added"] += 1
    return JsonResponse(out)
