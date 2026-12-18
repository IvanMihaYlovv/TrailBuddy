from django.contrib import admin

from trailbuddy.hikes.models import Hike


@admin.register(Hike)
class HikeAdmin(admin.ModelAdmin):
    list_display = ('title', 'trail', 'organizer', 'start_datetime', 'status', 'max_participants')
    list_filter = ('status', 'start_datetime')
    search_fields = ('title', 'trail__name', 'organizer__username')
    filter_horizontal = ('participants', )
    date_hierarchy = 'start_datetime'
