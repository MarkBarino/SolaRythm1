from django.contrib import admin
from .models import EnergyTelemetry, SolarSystem


@admin.register(SolarSystem)
class SolarSystemAdmin(admin.ModelAdmin):
    list_display = ["system_identifier", "system_name", "user", "status", "created_at"]
    list_filter = ["status"]

@admin.register(EnergyTelemetry)
class EnergyTelemetryAdmin(admin.ModelAdmin):
    list_display = [
        "solar_system",
        "recorded_at",
        "solar_generation_w",
        "household_consumption_w",
        "battery_level_pct",
        "grid_usage_w",
        "power_source",
    ]
    list_filter = ["power_source", "solar_system"]    