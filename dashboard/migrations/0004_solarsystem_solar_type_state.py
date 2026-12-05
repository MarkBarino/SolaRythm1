from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("dashboard", "0003_energytelemetry_input_method_and_more"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddField(
                    model_name="solarsystem",
                    name="solar_type",
                    field=models.CharField(
                        choices=[
                            ("GRID_TIED", "Grid-tied"),
                            ("OFF_GRID", "Off-grid"),
                            ("HYBRID", "Hybrid"),
                        ],
                        max_length=30,
                    ),
                ),
            ],
        ),
    ]
