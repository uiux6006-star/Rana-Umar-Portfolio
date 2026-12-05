"""Skill connections are two-way (the admin saves them that way), but rows
seeded by a migration only got one direction. Add the missing reverse links."""

from django.db import migrations


def mirror(apps, schema_editor):
    Through = apps.get_model("base", "Skill").related.through
    pairs = set(Through.objects.values_list("from_skill_id", "to_skill_id"))
    missing = [Through(from_skill_id=b, to_skill_id=a) for a, b in pairs if (b, a) not in pairs]
    Through.objects.bulk_create(missing)


class Migration(migrations.Migration):

    dependencies = [
        ("base", "0024_seed_cms_content"),
    ]

    operations = [
        migrations.RunPython(mirror, migrations.RunPython.noop),
    ]
