from django import template

register = template.Library()


@register.filter
def stars(value):
    # 3.6 -> ★★★★☆
    try:
        rating = round(float(value))
    except (TypeError, ValueError):
        rating = 0

    if rating > 5:
        rating = 5

    return '★' * rating + '☆' * (5 - rating)


@register.filter
def difficulty_color(difficulty):
    colors = {
        'easy': 'success',
        'moderate': 'info',
        'hard': 'warning',
        'extreme': 'danger',
    }

    return colors.get(difficulty, 'secondary')


@register.filter
def hours_display(value):
    # 5.5 -> 5 h 30 min
    try:
        total_minutes = int(round(float(value) * 60))
    except (TypeError, ValueError):
        return ''

    hours = total_minutes // 60
    minutes = total_minutes % 60

    if minutes == 0:
        return f'{hours} h'

    if hours == 0:
        return f'{minutes} min'

    return f'{hours} h {minutes} min'


@register.filter
def can_manage(obj, user):
    return obj.can_be_managed_by(user)


@register.simple_tag
def user_display_name(user):
    return user.profile.get_full_name()
