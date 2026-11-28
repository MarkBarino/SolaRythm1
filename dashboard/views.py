from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView
from accounts.models import CustomUser
from .forms import SolarSystemForm
from .models import SolarSystem


class AdminPanelView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = "dashboard/admin_panel.html"

    def test_func(self):
        return self.request.user.role == CustomUser.Role.ADMIN


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["member_count"] = CustomUser.objects.count()
        context["is_admin"] = self.request.user.role == CustomUser.Role.ADMIN
        context["active_system"] = SolarSystem.objects.filter(
            user=self.request.user, status=SolarSystem.Status.ACTIVE
        ).first()
        context["systems_count"] = SolarSystem.objects.filter(user=self.request.user).count()
        return context


class SolarSystemListView(LoginRequiredMixin, ListView):
    model = SolarSystem
    template_name = "dashboard/system_list.html"
    context_object_name = "systems"

    def get_queryset(self):
        return SolarSystem.objects.filter(user=self.request.user).order_by("-created_at")


class SolarSystemCreateView(LoginRequiredMixin, CreateView):
    model = SolarSystem
    form_class = SolarSystemForm
    template_name = "dashboard/system_form.html"
    success_url = reverse_lazy("system_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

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

    def form_valid(self, form):
        messages.success(self.request, "Solar system updated successfully.")
        return super().form_valid(form)


class SolarSystemDeleteView(LoginRequiredMixin, DeleteView):
    model = SolarSystem
    template_name = "dashboard/system_confirm_delete.html"
    success_url = reverse_lazy("system_list")

    def get_queryset(self):
        return SolarSystem.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Solar system deleted.")
        return super().form_valid(form)