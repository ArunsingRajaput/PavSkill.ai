from django import template

register = template.Library()


@register.filter
def split(value, arg):
    """
    Splits a string by the given argument.
    Usage: {{ value|split:"," }}
    """
    if value:
        return value.split(arg)
    return []


@register.filter
def usd_to_inr(value):
    """
    Converts USD amount to Indian Rupees.
    Conversion rate: 1 USD = 83 INR
    Usage: {{ salary|usd_to_inr }}
    """
    if value:
        try:
            usd_amount = float(value)
            inr_amount = usd_amount * 83
            return int(inr_amount)
        except (ValueError, TypeError):
            return value
    return value
