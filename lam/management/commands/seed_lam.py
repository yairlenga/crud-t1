from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from lam.models import Access, Billing, Level, ManageLevel, Operator, RunLevel


class Command(BaseCommand):
    help = "Seed baseline LAM system records."

    def handle(self, *args, **options):
        Billing.objects.get_or_create(
            tag="STD",
            defaults={"active": True, "lic_charge": True, "cpu_charge": True, "cpu_plan": "STD"},
        )
        Access.objects.get_or_create(
            tag="FULL",
            defaults={"active": True, "run": RunLevel.RUN, "manage": ManageLevel.OWNER},
        )
        Access.objects.get_or_create(
            tag="VIEW",
            defaults={"active": True, "run": RunLevel.VIEW, "manage": ManageLevel.NONE},
        )
        Operator.objects.get_or_create(
            tag="ADMIN",
            defaults={
                "email": "admin@example.com",
                "active": True,
                "create": Level.ALL,
                "update": Level.ALL,
                "approver": Level.ALL,
                "disable": Level.ALL,
                "remove": Level.ALL,
                "admin": True,
            },
        )
        User = get_user_model()
        user, _ = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com"},
        )
        user.email = "admin@example.com"
        user.is_staff = True
        user.is_superuser = True
        user.set_password("admin")
        user.save()
        self.stdout.write(self.style.SUCCESS("LAM seed data ready."))
