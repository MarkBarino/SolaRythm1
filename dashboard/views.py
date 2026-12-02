from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import transaction
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView
from accounts.models import CustomUser
from .forms import EnergyTelemetryForm, SolarSystemForm
from .models import EnergyTelemetry, SolarSystem


class AdminPanelView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_panel.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_systems = SolarSystem.objects.filter(user=self.request.user)
        active_system = user_systems.filter(status=SolarSystem.Status.ACTIVE).first()
        user_telemetry = EnergyTelemetry.objects.select_related("solar_system").filter(
            solar_system__user=self.request.user
        )

        context["member_count"] = CustomUser.objects.count()
        context["is_admin"] = self.request.user.role == CustomUser.Role.ADMIN
        context["active_system"] = active_system
        context["systems_count"] = user_systems.count()
        context["latest_telemetry"] = user_telemetry.order_by("-recorded_at").first()
        context["telemetry_count"] = user_telemetry.count()
        return context


class SolarSystemListView(LoginRequiredMixin, ListView):
    model = SolarSystem
    template_name = "dashboard/system_list.html"
    context_object_name = "systems"

    def get_queryset(self):
        return SolarSystem.objects.select_related("user").filter(
            user=self.request.user
        ).order_by("-created_at")


class SolarSystemCreateView(LoginRequiredMixin, CreateView):
    model = SolarSystem
    form_class = SolarSystemForm
    template_name = "dashboard/system_form.html"
    success_url = reverse_lazy("system_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    @transaction.atomic
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Solar system registered successfully.")
        return super().form_valid(form)


class SolarSystemUpdateView(LoginRequiredMixin, UpdateView):
    model = SolarSystem
    form_class = SolarSystemForm
    template_name = "dashboard/system_form.html"
    success_url = reverse_lazy("system_list")

    def get_queryset(self):
        return SolarSystem.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, "Solar system updated successfully.")
        return super().form_valid(form)


class SolarSystemDeleteView(LoginRequiredMixin, DeleteView):
    model = SolarSystem
    template_name = "dashboard/system_confirm_delete.html"
    success_url = reverse_lazy("system_list")

    def get_queryset(self):
        return SolarSystem.objects.filter(user=self.request.user)

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, "Solar system deleted.")
        return super().form_valid(form)


class EnergyTelemetryListView(LoginRequiredMixin, ListView):
    model = EnergyTelemetry
    template_name = "dashboard/telemetry_list.html"
    context_object_name = "records"

    def get_queryset(self):
        return (
            EnergyTelemetry.objects.select_related("solar_system")
            .filter(solar_system__user=self.request.user)
            .order_by("-recorded_at")
        )


class EnergyTelemetryCreateView(LoginRequiredMixin, CreateView):
    model = EnergyTelemetry
    form_class = EnergyTelemetryForm
    template_name = "dashboard/telemetry_form.html"
    success_url = reverse_lazy("telemetry_list")

    def get_initial(self):
        initial = super().get_initial()
        active_system = SolarSystem.objects.filter(
            user=self.request.user, status=SolarSystem.Status.ACTIVE
        ).first()
        if active_system:
            initial["solar_system"] = active_system
        else:
            first_system = SolarSystem.objects.filter(user=self.request.user).first()
            if first_system:
                initial["solar_system"] = first_system
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, "Energy telemetry reading logged successfully.")
        return super().form_valid(form)


class EnergyTelemetryUpdateView(LoginRequiredMixin, UpdateView):
    model = EnergyTelemetry
    form_class = EnergyTelemetryForm
    template_name = "dashboard/telemetry_form.html"
    success_url = reverse_lazy("telemetry_list")

    def get_queryset(self):
        return EnergyTelemetry.objects.select_related("solar_system").filter(
            solar_system__user=self.request.user
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, "Energy telemetry reading updated.")
        return super().form_valid(form)


class EnergyTelemetryDeleteView(LoginRequiredMixin, DeleteView):
    model = EnergyTelemetry
    template_name = "dashboard/telemetry_confirm_delete.html"
    success_url = reverse_lazy("telemetry_list")

    def get_queryset(self):
        return EnergyTelemetry.objects.select_related("solar_system").filter(
            solar_system__user=self.request.user
        )

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, "Energy telemetry reading deleted.")
        return super().form_valid(form)