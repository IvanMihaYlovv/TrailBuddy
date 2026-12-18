from django.contrib import admin

from trailbuddy.reviews.models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('title', 'trail', 'author', 'rating', 'created_at')
    list_filter = ('rating', )
    search_fields = ('title', 'content', 'author__username', 'trail__name')
