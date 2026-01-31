from django.contrib import admin
from .models import Assignment


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("id", "staff", "room", "day", "start", "end", "role", "group")
    list_filter = ("day", "room", "role", "group")
    search_fields = ("room", "group", "staff__first_name", "staff__last_name")
    ordering = ("day", "start")
