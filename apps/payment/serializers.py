from rest_framework import serializers
from .models import Payment, PaymentPlan


class PaymentSerializer(serializers.ModelSerializer):
    parent_name = serializers.SerializerMethodField()
    child_name = serializers.SerializerMethodField()
    balance = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    
    class Meta:
        model = Payment
        fields = [
            'id',
            'parent',
            'parent_name',
            'child',
            'child_name',
            'amount',
            'amount_paid',
            'balance',
            'payment_type',
            'status',
            'payment_method',
            'due_date',
            'payment_date',
            'description',
            'reference_number',
            'notes',
            'is_overdue',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'balance', 'is_overdue', 'created_at', 'updated_at']
    
    def get_parent_name(self, obj):
        return f"{obj.parent.first_name} {obj.parent.last_name}"
    
    def get_child_name(self, obj):
        if obj.child:
            return f"{obj.child.first_name} {obj.child.last_name}"
        return None


class PaymentPlanSerializer(serializers.ModelSerializer):
    parent_name = serializers.SerializerMethodField()
    child_name = serializers.SerializerMethodField()
    
    class Meta:
        model = PaymentPlan
        fields = [
            'id',
            'parent',
            'parent_name',
            'child',
            'child_name',
            'amount',
            'frequency',
            'start_date',
            'end_date',
            'is_active',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_parent_name(self, obj):
        return f"{obj.parent.first_name} {obj.parent.last_name}"
    
    def get_child_name(self, obj):
        if obj.child:
            return f"{obj.child.first_name} {obj.child.last_name}"
        return None
