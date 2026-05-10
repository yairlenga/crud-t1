from django.contrib import admin

from . import models


class StateAdmin(admin.ModelAdmin):
    list_display = ("__str__", "status", "created", "updated", "activated", "disabled", "removed")
    list_filter = ("status",)


@admin.register(models.Account)
class AccountAdmin(StateAdmin):
    list_display = ("tag", "name", "parent", "status", "billing", "renewal_date")
    search_fields = ("tag", "name", "long_name")


@admin.register(models.Contact)
class ContactAdmin(StateAdmin):
    list_display = ("key", "email", "account", "primary_user", "status")
    search_fields = ("key", "email", "name")


@admin.register(models.User)
class UserAdmin(StateAdmin):
    list_display = ("key", "account", "contact", "status", "country", "region")
    search_fields = ("key", "name")


@admin.register(models.Pool)
class PoolAdmin(StateAdmin):
    list_display = ("tag", "account", "owner", "status", "free_usage", "free_cpu")
    search_fields = ("tag", "name")


@admin.register(models.Asset)
class AssetAdmin(StateAdmin):
    list_display = ("tag", "product", "account", "pool", "owner", "status")
    search_fields = ("tag", "name")


@admin.register(models.AssetPermission)
class AssetPermissionAdmin(StateAdmin):
    list_display = ("user", "asset", "access", "status")


@admin.register(models.PoolPermission)
class PoolPermissionAdmin(StateAdmin):
    list_display = ("user", "pool", "access", "status")


for model in (
    models.Product,
    models.Billing,
    models.Access,
    models.Country,
    models.Region,
    models.Operator,
):
    admin.site.register(model)
