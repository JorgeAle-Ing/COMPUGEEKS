from django import template

register = template.Library()


@register.filter
def can_access_module(user, module):
    return user.is_authenticated and user.can_access_module(module)
