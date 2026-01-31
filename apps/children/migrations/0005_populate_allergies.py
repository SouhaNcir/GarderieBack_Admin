from django.db import migrations


def create_allergies(apps, schema_editor):
    Allergy = apps.get_model('children', 'Allergy')
    common = [
        'Peanuts',
        'Tree Nuts',
        'Milk',
        'Eggs',
        'Gluten',
        'Pollen',
        'Dust',
        'Seafood',
    ]
    for name in common:
        Allergy.objects.get_or_create(name=name)


class Migration(migrations.Migration):

    dependencies = [
        ('children', '0004_medication_pediatrician_and_more'),
    ]

    operations = [
        migrations.RunPython(create_allergies, reverse_code=migrations.RunPython.noop),
    ]
