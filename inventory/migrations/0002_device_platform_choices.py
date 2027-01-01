from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('inventory', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='device',
            name='device_type',
            field=models.CharField(
                choices=[
                    ('cisco_ios', 'Cisco IOS'),
                    ('huawei', 'Huawei VRP'),
                    ('mikrotik_routeros', 'MikroTik'),
                    ('linux', 'Linux'),
                    ('docker', 'Docker'),
                    ('aws', 'Amazon Web Services'),
                ],
                default='cisco_ios',
                max_length=30,
            ),
        ),
    ]
