from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    dependencies = [('Acordemos', '0011_remove_acta_descripcion')]

    operations = [
        # Django evaluates this default in Python; preserve the existing table
        # when only the callable default changes.
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[migrations.AlterField(
                model_name='reunion', name='fechaEnvio',
                field=models.DateTimeField(blank=True, default=django.utils.timezone.now),
            )],
        ),
    ]
