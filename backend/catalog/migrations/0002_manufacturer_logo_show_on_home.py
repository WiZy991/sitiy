from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.db import migrations, models


HOME_MANUFACTURERS = [
    ("Гурман-М", "gurman-m", "gurman-m.jpg", 1),
    ("Prodinvest", "prodinvest", "prodinvest.jpg", 2),
    ("Компания Викинг", "viking", "vlmk.jpg", 3),
    ("Pacific", "pacific", "pacific.jpg", 4),
    ("ВРК", "vrk", "evraz.jpg", 5),
    ("Леко", "leko", "leko.jpg", 6),
]


def seed_home_manufacturers(apps, schema_editor):
    Manufacturer = apps.get_model("catalog", "Manufacturer")
    media_root = Path(settings.MEDIA_ROOT)
    for name, slug, filename, order in HOME_MANUFACTURERS:
        manufacturer, _ = Manufacturer.objects.update_or_create(
            slug=slug,
            defaults={"name": name, "show_on_home": True, "sort_order": order},
        )
        source = media_root / "manufacturers" / filename
        if source.exists() and not manufacturer.logo:
            with source.open("rb") as handle:
                manufacturer.logo.save(filename, File(handle), save=True)


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="manufacturer",
            options={
                "ordering": ["sort_order", "name"],
                "verbose_name": "Производитель",
                "verbose_name_plural": "Производители",
            },
        ),
        migrations.AddField(
            model_name="manufacturer",
            name="logo",
            field=models.ImageField(blank=True, upload_to="manufacturers/", verbose_name="Логотип"),
        ),
        migrations.AddField(
            model_name="manufacturer",
            name="show_on_home",
            field=models.BooleanField(default=False, verbose_name="Показывать на главной"),
        ),
        migrations.AddField(
            model_name="manufacturer",
            name="sort_order",
            field=models.PositiveIntegerField(default=0, verbose_name="Порядок"),
        ),
        migrations.RunPython(seed_home_manufacturers, migrations.RunPython.noop),
    ]
