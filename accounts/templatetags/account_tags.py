from django import template

register = template.Library()


@register.simple_tag
def account_identity(user):
    """Return presentation-ready identity values for an authenticated user."""
    if not user or not user.is_authenticated:
        return {
            "display_name": "",
            "initials": "",
            "role_label": "",
            "username": "",
            "email": "",
        }

    display_name = user.get_full_name().strip() or user.get_username()
    name_parts = display_name.split()

    initials = "".join(part[0] for part in name_parts[:2]).upper()

    return {
        "display_name": display_name,
        "initials": initials,
        "role_label": user.get_role_display(),
        "username": user.get_username(),
        "email": user.email,
    }
