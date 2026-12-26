
from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'reference',
        'order',
        'amount',
        'status',
        'provider',
        'created_at',
    )

    list_filter = (
        'status',
        'provider',
        'created_at',
    )

    search_fields = (
        'reference',
        'order__order_number',
        'order__customer__username',
        'gateway_transaction_id',
    )

    readonly_fields = (
        'reference',
        'created_at',
        'updated_at',
    )
