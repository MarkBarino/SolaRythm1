from django.urls import path
from .views import (
    AdminPanelView,
    DashboardView,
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
]