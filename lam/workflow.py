from __future__ import annotations

from datetime import date

from django.core.exceptions import ValidationError

from .models import Status


TRANSITIONS = {
    Status.NEW: (Status.ACTIVE,),
    Status.ACTIVE: (Status.SUSPENDED, Status.DISABLED),
    Status.SUSPENDED: (Status.ACTIVE, Status.DISABLED),
    Status.DISABLED: (Status.ACTIVE, Status.SUSPENDED, Status.REMOVED),
    Status.REMOVED: (Status.NEW,),
}


LABELS = {
    Status.ACTIVE: "Restore / approve to ACTIVE",
    Status.SUSPENDED: "Move to SUSPENDED",
    Status.DISABLED: "Move to DISABLED",
    Status.REMOVED: "Move to REMOVED",
    Status.NEW: "Re-introduce as NEW",
}


def available_transitions(status: str) -> tuple[str, ...]:
    return tuple(TRANSITIONS.get(status or Status.NEW, ()))


def apply_transition(instance, target: str) -> None:
    current = instance.status or Status.NEW
    if target not in available_transitions(current):
        raise ValidationError(f"Invalid workflow transition: {current} to {target}")

    today = date.today()
    instance.status = target
    instance.updated = today
    if target == Status.ACTIVE and not instance.activated:
        instance.activated = today
    elif target == Status.DISABLED:
        instance.disabled = today
    elif target == Status.REMOVED:
        instance.removed = today
    elif target == Status.NEW:
        instance.activated = None
        instance.disabled = None
        instance.removed = None
    instance.full_clean()
    instance.save()
