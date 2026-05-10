from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models


class Status(models.TextChoices):
    NEW = "NEW", "New"
    ACTIVE = "ACTIVE", "Active"
    SUSPENDED = "SUSPENDED", "Suspended"
    DISABLED = "DISABLED", "Disabled"
    REMOVED = "REMOVED", "Removed"


class Level(models.TextChoices):
    NONE = "NONE", "None"
    BASIC = "BASIC", "Basic"
    ALL = "ALL", "All"


class RunLevel(models.TextChoices):
    RUN = "RUN", "Run"
    VIEW = "VIEW", "View"
    NONE = "NONE", "None"


class ManageLevel(models.TextChoices):
    OWNER = "OWNER", "Owner"
    MANAGER = "MANAGER", "Manager"
    NONE = "NONE", "None"


class NameFields(models.Model):
    short_name = models.CharField(max_length=16, blank=True, null=True)
    name = models.CharField(max_length=32, blank=True, null=True)
    long_name = models.CharField(max_length=80, blank=True, null=True)

    class Meta:
        abstract = True


class DetailFields(models.Model):
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        abstract = True


class DateFields(models.Model):
    created = models.DateField(blank=True, null=True)
    updated = models.DateField(blank=True, null=True)
    activated = models.DateField(blank=True, null=True)
    disabled = models.DateField(blank=True, null=True)
    removed = models.DateField(blank=True, null=True)
    expiration = models.DateField(blank=True, null=True)

    class Meta:
        abstract = True


class StateFields(NameFields, DetailFields, DateFields):
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)

    class Meta:
        abstract = True


class LocationFields(models.Model):
    country = models.ForeignKey("Country", on_delete=models.PROTECT, blank=True, null=True)
    region = models.ForeignKey("Region", on_delete=models.PROTECT, blank=True, null=True)

    class Meta:
        abstract = True


class Product(NameFields, DetailFields):
    tag = models.CharField(max_length=12, primary_key=True)
    active = models.BooleanField(blank=True, null=True)

    def __str__(self) -> str:
        return self.name or self.tag


class Billing(models.Model):
    tag = models.CharField(max_length=12, primary_key=True)
    active = models.BooleanField(blank=True, null=True)
    lic_charge = models.BooleanField(blank=True, null=True)
    cpu_charge = models.BooleanField(blank=True, null=True)
    cpu_plan = models.CharField(max_length=12, blank=True, null=True)

    def __str__(self) -> str:
        return self.tag


class Access(models.Model):
    tag = models.CharField(max_length=12, primary_key=True)
    active = models.BooleanField(blank=True, null=True)
    run = models.CharField(max_length=8, choices=RunLevel.choices, blank=True, null=True)
    manage = models.CharField(max_length=8, choices=ManageLevel.choices, blank=True, null=True)

    def __str__(self) -> str:
        return self.tag


class Country(NameFields):
    tag = models.CharField(max_length=3, primary_key=True)
    active = models.BooleanField(blank=True, null=True)

    def __str__(self) -> str:
        return self.name or self.tag


class Region(NameFields):
    tag = models.CharField(max_length=12, primary_key=True)
    active = models.BooleanField(blank=True, null=True)
    country = models.ForeignKey(Country, on_delete=models.PROTECT, blank=True, null=True)

    def __str__(self) -> str:
        return self.name or self.tag


class Operator(models.Model):
    tag = models.CharField(max_length=12, unique=True)
    email = models.EmailField(blank=True, null=True)
    active = models.BooleanField(blank=True, null=True)
    create = models.CharField(max_length=8, choices=Level.choices, blank=True, null=True)
    update = models.CharField(max_length=8, choices=Level.choices, blank=True, null=True)
    approver = models.CharField(max_length=8, choices=Level.choices, blank=True, null=True)
    disable = models.CharField(max_length=8, choices=Level.choices, blank=True, null=True)
    remove = models.CharField(max_length=8, choices=Level.choices, blank=True, null=True)
    admin = models.BooleanField(blank=True, null=True)

    def __str__(self) -> str:
        return self.tag


class Account(StateFields, LocationFields):
    tag = models.CharField(max_length=12, unique=True)
    parent = models.ForeignKey("self", on_delete=models.PROTECT, blank=True, null=True)
    renewal_date = models.DateField(blank=True, null=True)
    billing = models.ForeignKey(Billing, on_delete=models.PROTECT, blank=True, null=True)

    def clean(self) -> None:
        super().clean()
        if self.parent_id and self.pk and self.parent_id == self.pk:
            raise ValidationError({"parent": "Account cannot be its own parent."})
        if self.parent and self.parent.parent_id:
            raise ValidationError({"parent": "Parent account cannot have a parent."})
        if self.pk and self.parent_id and Account.objects.filter(parent_id=self.pk).exclude(pk=self.pk).exists():
            raise ValidationError({"parent": "An account with a parent cannot also be a parent."})

    @property
    def root_account_id(self) -> int | None:
        return self.parent_id or self.pk

    def __str__(self) -> str:
        return self.name or self.tag


class Contact(StateFields):
    key = models.CharField(max_length=16, unique=True)
    email = models.EmailField(unique=True)
    primary_user = models.ForeignKey("User", on_delete=models.SET_NULL, blank=True, null=True, related_name="primary_for_contacts")
    account = models.ForeignKey(Account, on_delete=models.PROTECT)

    def __str__(self) -> str:
        return self.name or self.email


class User(StateFields, LocationFields):
    key = models.CharField(max_length=16, unique=True)
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    contact = models.ForeignKey(Contact, on_delete=models.PROTECT)

    def clean(self) -> None:
        super().clean()
        if self.account_id and self.contact_id:
            if self.account.root_account_id != self.contact.account.root_account_id:
                raise ValidationError("User account and contact account must be in the same parent account.")

    def __str__(self) -> str:
        return self.name or self.key


class Pool(StateFields):
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    tag = models.CharField(max_length=12)
    owner = models.ForeignKey(Contact, on_delete=models.PROTECT, blank=True, null=True)
    free_usage = models.BooleanField(blank=True, null=True)
    free_cpu = models.BooleanField(blank=True, null=True)

    class Meta:
        unique_together = (("account", "tag"),)

    def __str__(self) -> str:
        return f"{self.account}:{self.tag}"


class Asset(StateFields):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    tag = models.CharField(max_length=12)
    pool = models.ForeignKey(Pool, on_delete=models.PROTECT, blank=True, null=True)
    owner = models.ForeignKey(Contact, on_delete=models.PROTECT, blank=True, null=True)
    expiration_date = models.DateField(blank=True, null=True)
    s1 = models.CharField(max_length=12, blank=True, null=True)
    s2 = models.CharField(max_length=12, blank=True, null=True)
    s3 = models.CharField(max_length=12, blank=True, null=True)
    i1 = models.IntegerField(blank=True, null=True)
    i2 = models.IntegerField(blank=True, null=True)
    i3 = models.IntegerField(blank=True, null=True)
    free_usage = models.BooleanField(blank=True, null=True)
    free_cpu = models.BooleanField(blank=True, null=True)

    class Meta:
        unique_together = (("product", "account", "tag"),)

    def clean(self) -> None:
        super().clean()
        if self.pool_id and self.pool.account_id != self.account_id:
            raise ValidationError({"pool": "Pool must match the asset account."})

    def __str__(self) -> str:
        return f"{self.product}:{self.account}:{self.tag}"


class AssetPermission(DateFields):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    asset = models.ForeignKey(Asset, on_delete=models.PROTECT)
    access = models.ForeignKey(Access, on_delete=models.PROTECT)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)

    class Meta:
        unique_together = (("user", "asset"),)

    def __str__(self) -> str:
        return f"{self.user} -> {self.asset}"


class PoolPermission(DateFields):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    pool = models.ForeignKey(Pool, on_delete=models.PROTECT)
    access = models.ForeignKey(Access, on_delete=models.PROTECT)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)

    class Meta:
        unique_together = (("user", "pool"),)

    def __str__(self) -> str:
        return f"{self.user} -> {self.pool}"
