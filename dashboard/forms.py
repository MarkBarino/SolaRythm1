from django import forms
from .models import EnergyTelemetry, SolarSystem


class SolarSystemForm(forms.ModelForm):
    class Meta:
        model = SolarSystem
        fields = [
            "system_identifier", "system_name", "solar_type",
            "electricity_rate_per_kwh", "billing_currency", "status",
        ]
        widgets = {
            "system_identifier": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., SR-2026-001"}
            ),
            "system_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Rooftop Hybrid 5kW"}
            ),
            "solar_type": forms.Select(attrs={"class": "form-select"}),
            "electricity_rate_per_kwh": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.0001", "min": "0", "placeholder": "e.g., 12.50"}
            ),
            "billing_currency": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self.fields["solar_type"].help_text = "Choose how your system connects to power: grid-tied, off-grid, or hybrid."
        self.fields["electricity_rate_per_kwh"].label = "Electricity rate per kWh"
        self.fields["electricity_rate_per_kwh"].help_text = "Copy the energy charge from your electricity bill. Leave both rate and currency blank to skip the estimate."
        self.fields["billing_currency"].label = "Bill currency"
        self.fields["billing_currency"].help_text = "Choose the currency used for your rate."

    def clean(self):
        cleaned_data = super().clean()
        self.instance.user = self.user
        rate = cleaned_data.get("electricity_rate_per_kwh")
        currency = cleaned_data.get("billing_currency")
        if rate is not None and not currency:
            self.add_error("billing_currency", "Choose a currency for this electricity rate.")
        if currency and rate is None:
            self.add_error("electricity_rate_per_kwh", "Enter your electricity rate, or leave the currency blank.")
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
        self.fields["solar_system"].help_text = "Choose which installation this reading belongs to."
        self.fields["recorded_at"].help_text = "When these values were measured."
        self.fields["solar_generation_w"].help_text = "Power produced by your solar panels, in watts (W)."
        self.fields["household_consumption_w"].help_text = "Power used by your home, in watts (W)."
        self.fields["battery_level_pct"].help_text = "Current battery charge, from 0 to 100 percent."
        self.fields["grid_usage_w"].help_text = "Power drawn from the utility grid, in watts (W). Enter 0 if none."
        if user:
            self.fields["solar_system"].queryset = SolarSystem.objects.filter(user=user)
