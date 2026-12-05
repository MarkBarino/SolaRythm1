from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from datetime import timedelta
from decimal import Decimal
from django.db import transaction
from django.db.models import Avg, Count, Max, Q
from django.shortcuts import redirect
from django.utils import timezone
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView
from accounts.models import CustomUser
from .forms import EnergyTelemetryForm, SolarSystemForm
from .models import EnergyTelemetry, SolarSystem


class AdminPanelView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_panel.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_query = self.request.GET.get("users", "").strip()
        system_query = self.request.GET.get("systems", "").strip()
        telemetry_query = self.request.GET.get("telemetry", "").strip()

        users = CustomUser.objects.all().order_by("-date_joined")
        if user_query:
            users = users.filter(
                Q(username__icontains=user_query)
                | Q(email__icontains=user_query)
                | Q(first_name__icontains=user_query)
                | Q(last_name__icontains=user_query)
            )

        systems = SolarSystem.objects.select_related("user").all().order_by("-created_at")
        if system_query:
            systems = systems.filter(
                Q(system_name__icontains=system_query)
                | Q(system_identifier__icontains=system_query)
                | Q(user__username__icontains=system_query)
            )

        readings = EnergyTelemetry.objects.select_related("solar_system", "solar_system__user").all()
        if telemetry_query:
            readings = readings.filter(
                Q(solar_system__system_name__icontains=telemetry_query)
                | Q(solar_system__system_identifier__icontains=telemetry_query)
                | Q(solar_system__user__username__icontains=telemetry_query)
                | Q(power_source__icontains=telemetry_query)
            )
        readings = readings.order_by("-recorded_at")

        context.update({
            "total_users": CustomUser.objects.count(),
            "student_count": CustomUser.objects.filter(role=CustomUser.Role.STUDENT).count(),
            "admin_count": CustomUser.objects.filter(role=CustomUser.Role.ADMIN).count(),
            "active_system_count": SolarSystem.objects.filter(status=SolarSystem.Status.ACTIVE).count(),
            "inactive_system_count": SolarSystem.objects.filter(status=SolarSystem.Status.INACTIVE).count(),
            "system_count": SolarSystem.objects.count(),
            "telemetry_count": EnergyTelemetry.objects.count(),
            "recent_reading_count": EnergyTelemetry.objects.filter(
                recorded_at__gte=timezone.now() - timedelta(days=7)
            ).count(),
            "users": users[:8],
            "systems": systems[:8],
            "readings": readings[:10],
            "user_query": user_query,
            "system_query": system_query,
            "telemetry_query": telemetry_query,
        })
        return context


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not SolarSystem.objects.filter(
            user=request.user
        ).exists():
            messages.info(request, "Register a solar system before opening your dashboard.")
            return redirect("system_create")
        return super().dispatch(request, *args, **kwargs)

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
        latest = context["latest_telemetry"]
        context["data_freshness"] = (
            "fresh" if latest and (timezone.now() - latest.recorded_at).total_seconds() <= 15 * 60
            else "stale" if latest else "none"
        )
        context["telemetry_count"] = user_telemetry.count()
        summary_system = active_system or user_systems.order_by("-created_at").first()
        summary_start = timezone.now() - timedelta(days=30)
        summary_records = EnergyTelemetry.objects.filter(
            solar_system=summary_system, recorded_at__gte=summary_start
        )
        summary = summary_records.aggregate(
            reading_count=Count("id"),
            average_generation=Avg("solar_generation_w"),
            peak_generation=Max("solar_generation_w"),
            average_consumption=Avg("household_consumption_w"),
            average_grid=Avg("grid_usage_w"),
        )
        context["summary_system"] = summary_system
        context["summary"] = summary
        context["summary_start"] = summary_start
        context["estimated_monthly_kwh"] = None
        context["estimated_monthly_bill"] = None
        if summary["average_grid"] is not None:
            # Approximation: sample-average grid draw is assumed to continue 24 hours/day for 30 days.
            context["estimated_monthly_kwh"] = (
                summary["average_grid"] * Decimal("24") * Decimal("30") / Decimal("1000")
            )
            if summary_system.electricity_rate_per_kwh is not None and summary_system.billing_currency:
                context["estimated_monthly_bill"] = (
                    context["estimated_monthly_kwh"] * summary_system.electricity_rate_per_kwh
                )
        history = list(user_telemetry.order_by("-recorded_at")[:24])
        history.reverse()
        context["chart_data"] = {
            "labels": [item.recorded_at.strftime("%b %d, %H:%M") for item in history],
            "generation": [float(item.solar_generation_w) for item in history],
            "consumption": [float(item.household_consumption_w) for item in history],
        }
        device_latest = None
        if active_system:
            device_latest = EnergyTelemetry.objects.filter(
                solar_system=active_system, input_method=EnergyTelemetry.InputMethod.DEVICE
            ).order_by("-recorded_at").first()
        context["device_last_seen"] = device_latest
        if not device_latest:
            context["device_status"] = "manual"
        elif (timezone.now() - device_latest.recorded_at).total_seconds() <= 15 * 60:
            context["device_status"] = "connected"
        else:
            context["device_status"] = "offline"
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

    def get_success_url(self):
        if self.request.session.pop("solar_setup_onboarding", False):
            return reverse_lazy("dashboard")
        return super().get_success_url()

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
