from django.contrib import admin
from .models import Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'capacity', 'is_active', 'created_at']
    list_filter = ['group', 'is_active']
    search_fields = ['name', 'description']
    ordering = ['group', 'name']
