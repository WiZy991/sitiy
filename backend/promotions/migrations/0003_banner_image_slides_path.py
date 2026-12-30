from pathlib import Path

from django.conf import settings
from django.db import migrations, models


def _safe_slide_name(filename: str) -> str:
    name = Path(filename).name
    lowered = name.lower()
    if lowered.startswith("banner-"):
        name = "slide-" + name[7:]
    elif "banner" in lowered:
        name = name.replace("banner", "slide").replace("Banner", "slide")
    return name


def move_banner_images_to_slides(apps, schema_editor):
    Banner = apps.get_model("promotions", "Banner")
    media_root = Path(settings.MEDIA_ROOT)
    slides_dir = media_root / "slides"
    slides_dir.mkdir(parents=True, exist_ok=True)

    for banner in Banner.objects.exclude(image=""):
        old_name = banner.image.name
        if not old_name:
            continue
        new_name = f"slides/{_safe_slide_name(old_name)}"
        if old_name == new_name:
            continue
        old_path = media_root / old_name
        new_path = media_root / new_name
        if old_path.exists():
            if new_path.exists() and new_path != old_path:
                new_path.unlink()
            old_path.replace(new_path)
        banner.image.name = new_name
        banner.save(update_fields=["image"])


class Migration(migrations.Migration):
    dependencies = [
        ("promotions", "0002_alter_banner_options_banner_bg_color_banner_ends_at_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="banner",
            name="image",
            field=models.ImageField(blank=True, upload_to="slides/", verbose_name="Изображение"),
        ),
        migrations.RunPython(move_banner_images_to_slides, migrations.RunPython.noop),
    ]
