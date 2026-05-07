# Generated migration for Movie model fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0009_finalbooking'),
    ]

    operations = [
        migrations.AddField(
            model_name='movie',
            name='genre',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AddField(
            model_name='movie',
            name='rating',
            field=models.FloatField(default=0.0),
        ),
        migrations.AddField(
            model_name='movie',
            name='language',
            field=models.CharField(default='Tamil', max_length=50),
        ),
        migrations.AlterField(
            model_name='movie',
            name='duration',
            field=models.CharField(default='0h 0m', max_length=20),
        ),
    ]
