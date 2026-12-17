from django import template

register = template.Library()

@register.filter
def is_worker_user(user):
    """Returns True if this user has a WorkerProfile."""
    return hasattr(user, 'worker_profile')

@register.filter
def has_review(booking):
    """Returns True if this booking already has a review."""
    return hasattr(booking, 'review')

@register.filter
def star_range(rating):
    """Convert rating number to a range for star display."""
    try:
        return range(int(float(rating)))
    except (ValueError, TypeError):
        return range(0)
