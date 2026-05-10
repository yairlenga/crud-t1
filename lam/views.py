from __future__ import annotations

from dataclasses import dataclass

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import models
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from . import models as lam_models
from .workflow import LABELS, apply_transition, available_transitions


@dataclass(frozen=True)
class EntityConfig:
    key: str
    title: str
    model: type[models.Model]
    section: str
    list_fields: tuple[str, ...]
    stateful: bool = False


ENTITIES: dict[str, EntityConfig] = {
    "account": EntityConfig("account", "Accounts", lam_models.Account, "Data entities", ("tag", "name", "parent", "status", "billing"), True),
    "contact": EntityConfig("contact", "Contacts", lam_models.Contact, "Data entities", ("key", "email", "account", "primary_user", "status"), True),
    "user": EntityConfig("user", "Users", lam_models.User, "Data entities", ("key", "account", "contact", "status"), True),
    "pool": EntityConfig("pool", "Pools", lam_models.Pool, "Data entities", ("tag", "account", "owner", "status"), True),
    "asset": EntityConfig("asset", "Assets", lam_models.Asset, "Data entities", ("tag", "product", "account", "pool", "status"), True),
    "asset_permission": EntityConfig("asset_permission", "Asset Permissions", lam_models.AssetPermission, "Data entities", ("user", "asset", "access", "status"), True),
    "pool_permission": EntityConfig("pool_permission", "Pool Permissions", lam_models.PoolPermission, "Data entities", ("user", "pool", "access", "status"), True),
    "product": EntityConfig("product", "Products", lam_models.Product, "System tables", ("tag", "active", "name")),
    "billing": EntityConfig("billing", "Billing", lam_models.Billing, "System tables", ("tag", "active", "lic_charge", "cpu_charge", "cpu_plan")),
    "access": EntityConfig("access", "Access", lam_models.Access, "System tables", ("tag", "active", "run", "manage")),
    "country": EntityConfig("country", "Countries", lam_models.Country, "System tables", ("tag", "active", "name")),
    "region": EntityConfig("region", "Regions", lam_models.Region, "System tables", ("tag", "active", "country", "name")),
    "operator": EntityConfig("operator", "Operators", lam_models.Operator, "System tables", ("tag", "email", "active", "create", "update", "admin")),
}


def entity_nav() -> dict[str, list[EntityConfig]]:
    return {
        "Data entities": [entity for entity in ENTITIES.values() if entity.section == "Data entities"],
        "System tables": [entity for entity in ENTITIES.values() if entity.section == "System tables"],
        "Reports": [],
    }


def config_for(entity: str) -> EntityConfig:
    return ENTITIES.get(entity, ENTITIES["account"])


def form_for(config: EntityConfig, instance: models.Model | None = None) -> type[forms.ModelForm]:
    readonly = {"id", "status", "created", "updated", "activated", "disabled", "removed"}
    editable = [
        field.name
        for field in config.model._meta.fields
        if field.name not in readonly
    ]

    class DynamicForm(forms.ModelForm):
        class Meta:
            model = config.model
            fields = editable

    if instance is not None and config.stateful and getattr(instance, "status", None) == lam_models.Status.REMOVED:
        for field in DynamicForm.base_fields.values():
            field.disabled = True
    return DynamicForm


def object_for(config: EntityConfig, pk: str):
    return get_object_or_404(config.model, pk=pk)


@login_required
def entity_page(request):
    config = config_for(request.GET.get("entity", "account"))
    selected = None
    if request.GET.get("pk"):
        selected = object_for(config, request.GET["pk"])
    show_form = selected is not None or request.GET.get("mode") == "new"
    form = form_for(config, selected)(instance=selected) if show_form else None
    records = config.model.objects.all().order_by("pk")[:200]
    transitions = []
    if selected and config.stateful:
        transitions = [(target, LABELS.get(target, target)) for target in available_transitions(selected.status)]
    return render(
        request,
        "lam/entity.html",
        {
            "config": config,
            "nav": entity_nav(),
            "form": form,
            "show_form": show_form,
            "records": records,
            "selected": selected,
            "list_fields": config.list_fields,
            "transitions": transitions,
        },
    )


@login_required
def create_record(request, entity: str):
    config = config_for(entity)
    form_class = form_for(config)
    form = form_class(request.POST)
    if form.is_valid():
        obj = form.save(commit=False)
        if config.stateful:
            obj.status = lam_models.Status.NEW
        obj.full_clean()
        obj.save()
        messages.success(request, "Record created.")
        return redirect(f"{reverse('home')}?entity={config.key}&pk={obj.pk}")
    messages.error(request, form.errors.as_text())
    return redirect(f"{reverse('home')}?entity={config.key}")


@login_required
def update_record(request, entity: str, pk: str):
    config = config_for(entity)
    obj = object_for(config, pk)
    if config.stateful and getattr(obj, "status", None) == lam_models.Status.REMOVED:
        messages.error(request, "Removed records cannot be edited. Restore through workflow first.")
        return redirect(f"{reverse('home')}?entity={config.key}&pk={obj.pk}")
    form_class = form_for(config, obj)
    form = form_class(request.POST, instance=obj)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.full_clean()
        obj.save()
        messages.success(request, "Record updated.")
    else:
        messages.error(request, form.errors.as_text())
    return redirect(f"{reverse('home')}?entity={config.key}&pk={obj.pk}")


@login_required
def workflow_record(request, entity: str, pk: str):
    config = config_for(entity)
    obj = object_for(config, pk)
    try:
        apply_transition(obj, request.POST.get("target", ""))
        messages.success(request, "Workflow transition applied.")
    except ValidationError as exc:
        messages.error(request, "; ".join(exc.messages))
    return redirect(f"{reverse('home')}?entity={config.key}&pk={obj.pk}")
