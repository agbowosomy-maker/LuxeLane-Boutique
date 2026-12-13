
from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        (
            "cart",
            "0004_cart_recovery_consent_at_cart_recovery_email_and_more",
        ),
    ]

    operations = [
        migrations.AddField(
            model_name="abandonedcartlog",
            name="cart_snapshot",
            field=models.JSONField(
                default=list,
                blank=True,
            ),
        ),
        migrations.AddField(
            model_name="abandonedcartlog",
            name="subtotal_snapshot",
            field=models.DecimalField(
                max_digits=12,
                decimal_places=2,
                default=Decimal("0.00"),
            ),
        ),
    ]
