from rest_framework import serializers
from .models import Invoice, InvoiceItem


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = [
            'id',
            'description',
            'quantity',
            'unit_price',
            'amount',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'amount', 'created_at', 'updated_at']


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, read_only=True)
    parent_name = serializers.SerializerMethodField()
    child_name = serializers.SerializerMethodField()
    balance = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    
    class Meta:
        model = Invoice
        fields = [
            'id',
            'invoice_number',
            'parent',
            'parent_name',
            'child',
            'child_name',
            'issue_date',
            'due_date',
            'payment_date',
            'status',
            'subtotal',
            'tax_rate',
            'tax_amount',
            'total',
            'paid_amount',
            'balance',
            'notes',
            'terms',
            'is_overdue',
            'items',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'subtotal', 'tax_amount', 'total', 'balance', 'is_overdue', 'created_at', 'updated_at']
    
    def get_parent_name(self, obj):
        if obj.parent:
            return f"{obj.parent.first_name} {obj.parent.last_name}"
        return None
    
    def get_child_name(self, obj):
        if obj.child:
            return f"{obj.child.first_name} {obj.child.last_name}"
        return None
