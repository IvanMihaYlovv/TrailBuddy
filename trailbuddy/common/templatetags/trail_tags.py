from django import template
from django.utils.html import format_html

register = template.Library()

DIFFICULTY_COLORS = {
    'easy': 'success',
    'moderate': 'info',
    'hard': 'warning',
    'extreme': 'danger',
}


@register.filter
def stars(value):
    """Shows a rating like 3.6 as ★★★★☆"""
    try:
        rating = round(float(value or 0))
    except (TypeError, ValueError):
        rating = 0

    rating = max(0, min(rating, 5))
    return '★' * rating + '☆' * (5 - rating)


@register.filter
def difficulty_badge(difficulty):
    color = DIFFICULTY_COLORS.get(difficulty, 'secondary')
    return format_html('<span class="badge text-bg-{}">{}</span>', color, str(difficulty).capitalize())


@register.filter
def hours_display(value):
    """5.5 -> '5 h 30 min'"""
    try:
        total_minutes = int(round(float(value) * 60))
    except (TypeError, ValueError):
        return ''

    hours, minutes = divmod(total_minutes, 60)

    if minutes == 0:
        return f'{hours} h'

    if hours == 0:
        return f'{minutes} min'

    return f'{hours} h {minutes} min'


@register.simple_tag(takes_context=True)
def url_with_page(context, page_number):
    """Builds ?page=X and keeps the current filters."""
    query_string = context.get('query_string', '')

    if query_string:
        return f'?{query_string}&page={page_number}'

    return f'?page={page_number}'


@register.inclusion_tag('partials/trail-card.html')
def trail_card(trail):
    return {'trail': trail}


@register.simple_tag
def user_display_name(user):
    profile = getattr(user, 'profile', None)

    if profile:
        return profile.get_full_name()

    return user.username


@register.filter
def can_manage(obj, user):
    """{% if review|can_manage:user %} - works with every object that has can_be_managed_by()"""
    return hasattr(obj, 'can_be_managed_by') and obj.can_be_managed_by(user)
