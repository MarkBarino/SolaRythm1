from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from .forms import CustomUserCreationForm, UserProfileForm
from .models import CustomUser


class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        response = super().form_valid(form)
        user = authenticate(
            self.request,
            username=self.object.get_username(),
            password=form.cleaned_data["password1"],
        )
        if user is not None:
            login(self.request, user)
            self.request.session["solar_setup_onboarding"] = True
            messages.success(
                self.request,
                "Your account is ready. Register your solar system to finish setup.",
            )
            return redirect("system_create")

        messages.success(
            self.request,
            "Your account was created. Log in to register your solar system and finish setup.",
        )
        return response


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = UserProfileForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("profile")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully.")
        return super().form_valid(form)
