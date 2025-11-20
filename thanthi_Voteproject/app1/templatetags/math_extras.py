from django import template

register = template.Library()

@register.filter
def sub(value, arg):
    """Subtract arg from value"""
    try:
        return float(value) - float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def div(value, arg):
    """Divide value by arg"""
    try:
        return float(value) / float(arg)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0

@register.filter
def mul(value, arg):
    """Multiply value by arg"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def to(value, arg):
    """Create a range from value to arg (inclusive)"""
    try:
        start = int(value)
        end = int(arg)
        return range(start, end + 1)
    except (ValueError, TypeError):
        return []

@register.filter
def get_item(dictionary, key):
    """Get item from dictionary by key"""
    if hasattr(dictionary, 'get'):
        return dictionary.get(key, {})
    return {}

@register.simple_tag
def range_tag(start, end):
    """Create a range from start to end (inclusive)"""
    try:
        return range(int(start), int(end) + 1)
    except (ValueError, TypeError):
        return []