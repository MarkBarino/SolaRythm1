
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

class SolarSystem(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="solar_systems",
    )
    system_identifier = models.CharField(max_length=50, unique=True)
    system_name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        # BR-03: A user may have at most one active residential solar system
        if self.status == self.Status.ACTIVE and self.user_id:
            existing_active = SolarSystem.objects.filter(
                user=self.user,
                status=self.Status.ACTIVE,
            ).exclude(pk=self.pk)
            if existing_active.exists():
                raise ValidationError(
                    "You already have an active solar system. Set it to Inactive before activating another."
                )

    def __str__(self):
        return f"{self.system_name} ({self.system_identifier})"
        

class EnergyTelemetry(models.Model):
    class PowerSource(models.TextChoices):
        SOLAR = "SOLAR", "Solar"
        GRID = "GRID", "Grid"
        BATTERY = "BATTERY", "Battery"

    solar_system = models.ForeignKey(
        SolarSystem,
        on_delete=models.CASCADE,
        related_name="telemetry_records",
    )
    recorded_at = models.DateTimeField(default=timezone.now)
    solar_generation_w = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    household_consumption_w = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    battery_level_pct = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    grid_usage_w = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    power_source = models.CharField(
        max_length=20,
        choices=PowerSource.choices,
        default=PowerSource.SOLAR,
    )

    def clean(self):
        # BR-13: A telemetry record cannot have a future recorded timestamp
        if self.recorded_at and self.recorded_at > timezone.now():
            raise ValidationError({"recorded_at": "Recorded timestamp cannot be in the future."})

    def save(self, *args, **kwargs):
        # BR-14, BR-15, BR-16: Derive primary power source automatically from stored values
        if self.solar_generation_w is not None and self.household_consumption_w is not None:
            if self.solar_generation_w >= self.household_consumption_w:
                self.power_source = self.PowerSource.SOLAR
            elif self.grid_usage_w and self.grid_usage_w > 0:
                self.power_source = self.PowerSource.GRID
            else:
                self.power_source = self.PowerSource.BATTERY
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.solar_system.system_identifier} @ {self.recorded_at:%Y-%m-%d %H:%M} ({self.power_source})"        