from datetime import date


def site_info(request):
    return {
        'project_name': 'TrailBuddy',
        'current_year': date.today().year,
    }
