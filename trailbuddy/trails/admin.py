from django.contrib import admin

from trailbuddy.trails.models import Region, Tag, Trail


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name', )
    prepopulated_fields = {'slug': ('name', )}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', )
    search_fields = ('name', )


@admin.register(Trail)
class TrailAdmin(admin.ModelAdmin):
    list_display = ('name', 'region', 'owner', 'difficulty', 'length_km', 'created_at')
    list_filter = ('difficulty', 'region', 'tags')
    search_fields = ('name', 'description', 'owner__username')
    filter_horizontal = ('tags', )
    readonly_fields = ('created_at', 'updated_at')
