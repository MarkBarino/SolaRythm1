from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import CustomUser
from .models import EnergyTelemetry, SolarSystem


class SolaRythmHardeningTests(TestCase):
    def setUp(self):
        self.user_a = CustomUser.objects.create_user(
            username="owner_a",
            email="a@example.com",
            password="StrongPassword123!",
        )
        self.user_b = CustomUser.objects.create_user(
            username="attacker_b",
            email="b@example.com",
            password="StrongPassword123!",
        )
        self.system_a = SolarSystem.objects.create(
            user=self.user_a,
            system_identifier="SR-TEST-001",
            system_name="Main Rooftop Solar",
            status=SolarSystem.Status.ACTIVE,
        )
        self.telemetry_a = EnergyTelemetry.objects.create(
            solar_system=self.system_a,
            recorded_at=timezone.now() - timedelta(hours=1),
            solar_generation_w=Decimal("2500.00"),
            household_consumption_w=Decimal("1200.00"),
            battery_level_pct=Decimal("85.00"),
            grid_usage_w=Decimal("0.00"),
        )

    # 1. Login required checks
    def test_core_views_require_login(self):
        protected_urls = [
            reverse("dashboard"),
            reverse("system_list"),
            reverse("system_create"),
            reverse("telemetry_list"),
            reverse("telemetry_create"),
        ]
        for url in protected_urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response.url)

    # 2. Valid input: SolarSystem creation
    def test_valid_solar_system_creation(self):
        self.client.login(username="attacker_b", password="StrongPassword123!")
        response = self.client.post(
            reverse("system_create"),
            {
                "system_identifier": "SR-TEST-002",
                "system_name": "Garage Array",
                "solar_type": SolarSystem.SolarType.HYBRID,
                "electricity_rate_per_kwh": "12.5000",
                "billing_currency": "PHP",
                "status": SolarSystem.Status.ACTIVE,
            },
        )
        self.assertRedirects(response, reverse("system_list"))
        self.assertTrue(
            SolarSystem.objects.filter(
                user=self.user_b, system_identifier="SR-TEST-002"
            ).exists()
        )

    # 3. Invalid input (BR-03): Block second active solar system for same user
    def test_invalid_second_active_solar_system_blocked(self):
        self.client.login(username="owner_a", password="StrongPassword123!")
        response = self.client.post(
            reverse("system_create"),
            {
                "system_identifier": "SR-TEST-003",
                "system_name": "Second Active System",
                "status": SolarSystem.Status.ACTIVE,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            SolarSystem.objects.filter(system_identifier="SR-TEST-003").exists()
        )

    # 4. Valid input + BR-14: Telemetry creation derives SOLAR power source
    def test_valid_telemetry_creation_derives_solar_source(self):
        self.client.login(username="owner_a", password="StrongPassword123!")
        recorded_str = (timezone.now() - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("telemetry_create"),
            {
                "solar_system": self.system_a.pk,
                "recorded_at": recorded_str,
                "solar_generation_w": "3000.00",
                "household_consumption_w": "1500.00",
                "battery_level_pct": "90.00",
                "grid_usage_w": "0.00",
            },
        )
        self.assertRedirects(response, reverse("telemetry_list"))
        latest = EnergyTelemetry.objects.order_by("-id").first()
        self.assertEqual(latest.power_source, EnergyTelemetry.PowerSource.SOLAR)

    # 5. Business rule BR-15: Telemetry creation derives GRID power source
    def test_telemetry_derives_grid_source_when_grid_used(self):
        record = EnergyTelemetry.objects.create(
            solar_system=self.system_a,
            recorded_at=timezone.now() - timedelta(minutes=5),
            solar_generation_w=Decimal("400.00"),
            household_consumption_w=Decimal("2000.00"),
            battery_level_pct=Decimal("30.00"),
            grid_usage_w=Decimal("1600.00"),
        )
        self.assertEqual(record.power_source, EnergyTelemetry.PowerSource.GRID)

    # 6. Invalid input (BR-13 & bounds): Future timestamp & battery > 100% rejected
    def test_invalid_telemetry_future_date_and_battery_bounds(self):
        self.client.login(username="owner_a", password="StrongPassword123!")
        future_str = (timezone.now() + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("telemetry_create"),
            {
                "solar_system": self.system_a.pk,
                "recorded_at": future_str,
                "solar_generation_w": "-50.00",
                "household_consumption_w": "1000.00",
                "battery_level_pct": "120.00",
                "grid_usage_w": "0.00",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(EnergyTelemetry.objects.count(), 1)

    # 7. Blocked cross-user access: Cannot edit or delete another user's SolarSystem
    def test_blocked_cross_user_solar_system_access(self):
        self.client.login(username="attacker_b", password="StrongPassword123!")
        edit_res = self.client.get(reverse("system_update", args=[self.system_a.pk]))
        del_res = self.client.post(reverse("system_delete", args=[self.system_a.pk]))
        self.assertEqual(edit_res.status_code, 404)
        self.assertEqual(del_res.status_code, 404)
        self.assertTrue(SolarSystem.objects.filter(pk=self.system_a.pk).exists())

    # 8. Blocked cross-user access: Cannot edit or delete another user's EnergyTelemetry
    def test_blocked_cross_user_telemetry_access(self):
        self.client.login(username="attacker_b", password="StrongPassword123!")
        edit_res = self.client.get(
            reverse("telemetry_update", args=[self.telemetry_a.pk])
        )
        del_res = self.client.post(
            reverse("telemetry_delete", args=[self.telemetry_a.pk])
        )
        self.assertEqual(edit_res.status_code, 404)
        self.assertEqual(del_res.status_code, 404)
        self.assertTrue(EnergyTelemetry.objects.filter(pk=self.telemetry_a.pk).exists())

    # 9. ISS-01 regression test: Telemetry create form auto-selects active system
    def test_telemetry_create_initial_selects_active_system(self):
        self.client.login(username="owner_a", password="StrongPassword123!")
        response = self.client.get(reverse("telemetry_create"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["form"].initial.get("solar_system"), self.system_a
        )

    # 10. Standard Feature: User profile update works for logged-in user
    def test_user_profile_update(self):
        self.client.login(username="owner_a", password="StrongPassword123!")
        response = self.client.post(
            reverse("profile"),
            {
                "first_name": "Mark",
                "last_name": "Barino",
                "email": "mark@example.com",
                "course": "BSIT",
            },
        )
        self.assertRedirects(response, reverse("profile"))
        self.user_a.refresh_from_db()
        self.assertEqual(self.user_a.course, "BSIT")