from django.db import migrations
from django.utils.text import slugify

REGIONS = {
    'Rila': 'The highest mountain in Bulgaria and the Balkans - home of Musala and the Seven Rila Lakes.',
    'Pirin': 'Rocky, alpine peaks, marble ridges and over 170 glacial lakes.',
    'Vitosha': 'The mountain right next to Sofia - perfect for a quick day hike.',
    'Stara Planina': 'The long Balkan range with waterfalls, huts and the highest peak Botev.',
    'Rhodopes': 'Green rolling hills, caves, gorges and old villages.',
}

TAGS = ['Lake', 'Waterfall', 'Peak', 'Hut', 'Family friendly', 'Dog friendly', 'Forest', 'Cave', 'Ridge']


def seed(apps, schema_editor):
    Region = apps.get_model('trails', 'Region')
    Tag = apps.get_model('trails', 'Tag')

    for name, description in REGIONS.items():
        Region.objects.get_or_create(name=name, defaults={'slug': slugify(name), 'description': description})

    for name in TAGS:
        Tag.objects.get_or_create(name=name)


def unseed(apps, schema_editor):
    Region = apps.get_model('trails', 'Region')
    Tag = apps.get_model('trails', 'Tag')

    Region.objects.filter(name__in=REGIONS.keys(), trails__isnull=True).delete()
    Tag.objects.filter(name__in=TAGS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('trails', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
