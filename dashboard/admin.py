from django.contrib import admin
from .models import SolarSystem


@admin.register(SolarSystem)
class SolarSystemAdmin(admin.ModelAdmin):
    list_display = ["system_identifier", "system_name", "user", "status", "created_at"]
    list_filter = ["status"]