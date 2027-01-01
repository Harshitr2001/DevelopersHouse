from django import template

register = template.Library()


@register.filter
def external_url(value):
    """Make a stored link safe for href. Links saved before validation may lack a scheme."""
    if value.lower().startswith(("http://", "https://")):
        return value
    return f"https://{value}"
