from django.urls import path
from .views import (
    AdminPanelView,
    DashboardView,
    EnergyTelemetryCreateView,
    EnergyTelemetryDeleteView,
    EnergyTelemetryListView,
    EnergyTelemetryUpdateView,
    SolarSystemCreateView,
    SolarSystemDeleteView,
    SolarSystemListView,
    SolarSystemUpdateView,
)

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("admin-panel/", AdminPanelView.as_view(), name="admin_panel"),
    path("systems/", SolarSystemListView.as_view(), name="system_list"),
    path("systems/add/", SolarSystemCreateView.as_view(), name="system_create"),
    path("systems/<int:pk>/edit/", SolarSystemUpdateView.as_view(), name="system_update"),
    path("systems/<int:pk>/delete/", SolarSystemDeleteView.as_view(), name="system_delete"),
    path("telemetry/", EnergyTelemetryListView.as_view(), name="telemetry_list"),
    path("telemetry/add/", EnergyTelemetryCreateView.as_view(), name="telemetry_create"),
    path("telemetry/<int:pk>/edit/", EnergyTelemetryUpdateView.as_view(), name="telemetry_update"),
    path("telemetry/<int:pk>/delete/", EnergyTelemetryDeleteView.as_view(), name="telemetry_delete"),
]