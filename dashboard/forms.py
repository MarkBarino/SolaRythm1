from django import forms
from .models import EnergyTelemetry, SolarSystem


class SolarSystemForm(forms.ModelForm):
    class Meta:
        model = SolarSystem
        fields = ["system_identifier", "system_name", "status"]
        widgets = {
            "system_identifier": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., SR-2026-001"}
            ),
            "system_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Rooftop Hybrid 5kW"}
            ),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        self.instance.user = self.user
        self.instance.status = cleaned_data.get("status")
        self.instance.clean()
        return cleaned_data

class EnergyTelemetryForm(forms.ModelForm):
    class Meta:
        model = EnergyTelemetry
        fields = [
            "solar_system",
            "recorded_at",
            "solar_generation_w",
            "household_consumption_w",
            "battery_level_pct",
            "grid_usage_w",
        ]
        widgets = {
            "solar_system": forms.Select(attrs={"class": "form-select"}),
            "recorded_at": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "solar_generation_w": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0"}
            ),
            "household_consumption_w": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0"}
            ),
            "battery_level_pct": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0", "max": "100"}
            ),
            "grid_usage_w": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0"}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields["solar_system"].queryset = SolarSystem.objects.filter(user=user)        