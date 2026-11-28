from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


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