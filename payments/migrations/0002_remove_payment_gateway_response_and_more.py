
import uuid

from django.db import migrations, models


def generate_payment_references(apps, schema_editor):
    Payment = apps.get_model('payments', 'Payment')

    for payment in Payment.objects.filter(reference__isnull=True).iterator():
        payment.reference = uuid.uuid4()
        payment.save(update_fields=['reference'])


class Migration(migrations.Migration):

    dependencies = [
        ('payments', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='payment',
            name='gateway_response',
        ),
        migrations.RemoveField(
            model_name='payment',
            name='payment_method',
        ),
        migrations.RemoveField(
            model_name='payment',
            name='transaction_id',
        ),
        migrations.AddField(
            model_name='payment',
            name='gateway_transaction_id',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='payment',
            name='idempotency_key',
            field=models.CharField(
                blank=True,
                max_length=100,
                null=True,
                unique=True,
            ),
        ),
        migrations.AddField(
            model_name='payment',
            name='provider',
            field=models.CharField(default='SIMULATED', max_length=50),
        ),
        migrations.AddField(
            model_name='payment',
            name='reference',
            field=models.UUIDField(
                null=True,
                editable=False,
            ),
        ),
        migrations.RunPython(
            generate_payment_references,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name='payment',
            name='reference',
            field=models.UUIDField(
                default=uuid.uuid4,
                editable=False,
                unique=True,
            ),
        ),
    ]
