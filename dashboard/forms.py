from django import forms
from .models import SolarSystem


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