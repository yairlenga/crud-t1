from django import template
from django.db import models
from django.urls import reverse
from django.utils.html import format_html


register = template.Library()


@register.filter
def attr(obj, name):
    return getattr(obj, name)


@register.simple_tag
def value_for(obj, field):
    value = getattr(obj, field)
    if isinstance(value, models.Model):
        entity = {
            "Account": "account",
            "Contact": "contact",
            "User": "user",
            "Pool": "pool",
            "Asset": "asset",
            "Product": "product",
            "Billing": "billing",
            "Access": "access",
            "Country": "country",
            "Region": "region",
            "Operator": "operator",
        }.get(value.__class__.__name__)
        if entity:
            return format_html(
                '<a href="{}?entity={}&pk={}">{}</a>',
                reverse("home"),
                entity,
                value.pk,
                str(value),
            )
        return str(value)
    if value is None:
        return "-"
    if value is True:
        return "yes"
    if value is False:
        return "no"
    return value
